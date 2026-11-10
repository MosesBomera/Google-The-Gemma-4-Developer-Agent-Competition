"""Check that a disguised task grades exactly like the original.

    python3 -I validate_disguise.py ORIG_TGZ TASKS_JSONL ORIG_ID DISG_DIR PYTHON

For the original and for the disguised copy (DISG_DIR/snapshots and DISG_DIR/tasks, from
disguise.py), it applies the test patch, runs the test files that patch touches with PYTHON,
then also applies the reference patch and runs them again. The disguised copy passes when:
- every test's outcome matches the original's, before and after the fix (test ids renamed);
- the reference fix turns at least one failing or uncollectable test into a pass;
- nothing in the disguised copy imports the original package name.
PYTHON should be an environment without the project itself installed, so that a missed
rename fails loudly instead of loading the real package.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from disguise import ALIASES, PROTECT, make_renamer, split_patch  # noqa: E402


def outcomes(repo: Path, test_files: list[str], python: str, tag: str) -> dict[str, str]:
    xml = repo.parent / f'{tag}.xml'
    # Each run gets its own temp dir: requests' zipped-path test reuses files it extracted to /tmp.
    tmp = repo.parent / f'{tag}-tmp'
    tmp.mkdir()
    subprocess.run([python, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--junitxml', str(xml), *test_files],
                   # src first, as the run notebook's 00_src.pth does for src-layout repos (requests, httpx)
                   cwd=repo, env={'PYTHONPATH': f'{repo}/src:{repo}', 'PATH': '/usr/bin:/bin', 'HOME': str(repo.parent),
                                  'PYTHONDONTWRITEBYTECODE': '1', 'TMPDIR': str(tmp)},
                   capture_output=True, text=True, timeout=900)
    result = {}
    if not xml.exists():
        return {'<no report>': 'error'}
    for case in ET.parse(xml).getroot().iter('testcase'):
        # Parametrized ids can embed the checkout's absolute path, which differs between copies.
        name = f"{case.get('classname')}::{case.get('name')}".replace(str(repo), '<repo>')
        state = 'passed'
        for child in case:
            if child.tag in ('failure', 'error'):
                state = 'failed'
            elif child.tag == 'skipped':
                state = 'skipped'
        result[name] = state
    return result


def run_variant(tgz: Path, task: dict, python: str, workdir: Path, tag: str):
    repo = workdir / tag / 'repo'
    repo.mkdir(parents=True)
    with tarfile.open(tgz) as tf:
        tf.extractall(repo, filter='data')
    test_files = [p for p, _ in split_patch(task['test_patch']) if p and p.endswith('.py') and Path(p).name.startswith('test')]
    # Some task patches end without a final newline, which git apply rejects as corrupt.
    apply = lambda text, name: subprocess.run(['git', 'apply', '--whitespace=nowarn', '-'], cwd=repo,
                                              input=text if text.endswith('\n') else text + '\n',
                                              text=True, capture_output=True, check=True)
    apply(task['test_patch'], 'tests')
    before = outcomes(repo, test_files, python, f'{tag}-before')
    apply(task['patch'], 'fix')
    after = outcomes(repo, test_files, python, f'{tag}-after')
    return test_files, before, after, repo


def main() -> int:
    orig_tgz, tasks_jsonl, orig_id, disg_dir, python = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]), sys.argv[5]
    orig = next(t for t in map(json.loads, tasks_jsonl.open()) if t['instance_id'] == orig_id)
    _, prefix, pairs = ALIASES[orig['repo']]
    rename = make_renamer(pairs, PROTECT.get(orig['repo'], ()))
    new_id = f"{prefix}_{orig_id.split('_')[-1]}"
    disg = json.loads((disg_dir / 'tasks' / f'{new_id}.json').read_text())
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        files_o, before_o, after_o, _ = run_variant(orig_tgz, orig, python, td, 'orig')
        files_d, before_d, after_d, repo_d = run_variant(disg_dir / 'snapshots' / f'{new_id}.tgz', disg, python, td, 'disg')
        old_pkg = orig['repo'].split('/')[1]   # the importable package: rich, fastapi, requests, httpx
        leaks =subprocess.run(['grep', '-rIlE', rf'^\s*(import|from)\s+{old_pkg}\b', '.'], cwd=repo_d, capture_output=True, text=True).stdout.split()
    mapped = lambda d: {rename(k): v for k, v in d.items()}
    same_before, same_after = mapped(before_o) == before_d, mapped(after_o) == after_d
    # A test absent before the fix could not be collected (its module failed to import), so it counts as failing.
    fixed = [k for k, v in after_d.items() if v == 'passed' and before_d.get(k, 'failed') == 'failed']
    count = lambda d, s: sum(v == s for v in d.values())
    ok = same_before and same_after and bool(fixed) and not leaks
    report = dict(original=orig_id, disguised=new_id, ok=ok, test_files=files_d,
                  same_before=same_before, same_after=same_after, fail_to_pass=len(fixed),
                  before=dict(passed=count(before_d, 'passed'), failed=count(before_d, 'failed')),
                  after=dict(passed=count(after_d, 'passed'), failed=count(after_d, 'failed')),
                  leaks=leaks[:10],
                  mismatches=sorted(k for k in set(mapped(after_o)) | set(after_d) if mapped(after_o).get(k) != after_d.get(k))[:10])
    print(json.dumps(report, indent=1))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
