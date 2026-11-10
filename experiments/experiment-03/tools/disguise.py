"""Disguise one task: rename the project everywhere, strip what names it, squash its history.

    python3 -I disguise.py SNAPSHOT_TGZ TASKS_JSONL TASK_ID OUT_DIR [--mess]

Writes, under OUT_DIR:
- snapshots/<NEW_ID>.tgz: the repository with every name of the project replaced, identifying
  files removed (READMEs, changelogs, docs, licence, CI config) and the git history squashed to
  one commit by a neutral author;
- tasks/<NEW_ID>.json: the task with the issue, hints, reference patch and test patch passed
  through the same renaming, hunks for removed files dropped, repo set to the alias and
  base_commit set to the squashed commit;
- reports/<NEW_ID>.json: what was renamed, removed and planted, and any original name left.

With --mess, the three test modules in MESS are added before the history is squashed.

The renaming is a fixed set of whole-word replacements applied line by line. Applying the same
line-local function to the files and to the patches keeps every hunk valid, because no line is
added or removed. validate_disguise.py checks the result by running the graded tests.
"""

from __future__ import annotations

import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

# Original repo: (alias repo, alias instance prefix, ordered replacements). Phrases come first,
# then names; each name is replaced only as a whole word part, so 'enrich' and 'Richard' stay.
ALIASES = {
    'Textualize/rich': ('acmeware/tessel', 'tessel', [
        ('Will McGugan', 'Dana Smith'), ('willmcgugan', 'danasmith'), ('McGugan', 'Smith'),
        ('Textualize', 'Acmeware'), ('textualize', 'acmeware'),
        ('richtheme', 'tesseltheme'), ('rich', 'tessel'), ('Rich', 'Tessel'), ('RICH', 'TESSEL'),
    ]),
    'fastapi/fastapi': ('northwind/quickserve', 'quickserve', [
        ('Sebastián Ramírez', 'J. Lopez'), ('Sebastian Ramirez', 'J. Lopez'), ('tiangolo', 'jlopez'), ('TIANGOLO', 'JLOPEZ'),
        ('FastAPIs', 'QuickServes'), ('FastAPI', 'QuickServe'), ('Fastapi', 'Quickserve'), ('fastapi', 'quickserve'), ('FASTAPI', 'QUICKSERVE'),
    ]),
    'psf/requests': ('harbor/fetchkit', 'fetchkit', [
        ('Kenneth Reitz', 'R. Okafor'), ('kennethreitz', 'rokafor'), ('psf/requests', 'harbor/fetchkit'),
        ('Python HTTP for Humans.', 'A small HTTP client.'), ('HTTP for Humans', 'HTTP client'),
        ('TestRequests', 'TestFetchkit'), ('requests', 'fetchkit'), ('Requests', 'Fetchkit'), ('REQUESTS', 'FETCHKIT'),
    ]),
    'encode/httpx': ('meridian/netio', 'netio', [
        ('Tom Christie', 'P. Novak'), ('tomchristie', 'pnovak'), ('encode/httpx', 'meridian/netio'),
        ('encode.io', 'meridian.dev'), ('ahttpx', 'anetio'),
        ('httpx', 'netio'), ('HTTPX', 'NETIO'), ('Httpx', 'Netio'),
    ]),
}

# Exact strings left unrenamed because a test pins a checksum computed from them. rich's SVG
# export hashes its title (default "Rich") into every element id, and test_console.py stores
# the expected ids, so renaming the title breaks two tests that the task doesn't touch.
PROTECT = {
    'Textualize/rich': ['title: str = "Rich"', '>Rich</text>'],
}

# --mess: three test modules of the kind a private repository's suite can carry, none of which
# a task's graded tests touch. Running the whole suite then stops at a collection error, and
# with --continue-on-collection-errors or per-file runs it meets an offline failure and a slow test.
MESS = {
    'tests/test_legacy_integration.py': (
        '"""Integration cases recorded against the legacy deployment."""\n'
        'from tests.recorded_cases import LEGACY_CASES  # written by the recording script, not committed\n\n\n'
        'def test_legacy_cases_replay():\n'
        '    for case in LEGACY_CASES:\n'
        '        assert case.replay() == case.expected\n'),
    'tests/test_remote_endpoints.py': (
        '"""Smoke tests against the staging server."""\n'
        'import urllib.request\n\n\n'
        'def test_staging_server_reachable():\n'
        "    with urllib.request.urlopen('https://staging.internal.example.com/health', timeout=5) as response:\n"
        '        assert response.status == 200\n'),
    'tests/test_stress.py': (
        '"""Sustained-load check."""\n'
        'import time\n\n\n'
        'def test_sustained_load():\n'
        '    deadline = time.monotonic() + 40\n'
        '    handled = 0\n'
        '    while time.monotonic() < deadline:\n'
        '        handled += 1\n'
        '        time.sleep(0.01)\n'
        '    assert handled > 0\n'),
}

# Words that contain a project name but are ordinary English; the leftover scan skips them.
ENGLISH = {'enrich', 'enriched', 'enriches', 'enriching', 'enrichment', 'richer', 'richest', 'richly', 'richness',
           'richard', 'richards', 'richardson', 'ostrich', 'ostriches', 'preparedrequests'}

# Files and folders that name the project and that no test should need. docs_src stays: it is code.
REMOVE = re.compile(
    r'^(README[^/]*|CHANGELOG[^/]*|CHANGES[^/]*|HISTORY[^/]*|CONTRIBUTORS[^/]*|CONTRIBUTING[^/]*|AUTHORS[^/]*|'
    r'CODE_OF_CONDUCT[^/]*|SECURITY[^/]*|FAQ[^/]*|LICENSE[^/]*|NOTICE[^/]*|CITATION[^/]*|mkdocs[^/]*\.ya?ml|'
    r'\.readthedocs\.ya?ml|\.pre-commit-config\.yaml|\.faq|\.github|docs|imgs|assets)(/|$)'
)


# A name starts after a non-letter, or right after an ANSI colour code such as \x1b[1;35m, which
# rich's stored test output puts directly before the word.
START = r'(?:(?<![A-Za-z])|(?<=\dm))'


def make_renamer(pairs, protect=()):
    rules = []
    holders = [(text, f'\0KEEP{i}\0') for i, text in enumerate(protect)]
    for old, new in pairs:
        if ' ' in old or '/' in old:
            rules.append((re.compile(re.escape(old)), new))
        elif old.isupper():
            rules.append((re.compile(START + re.escape(old) + r'(?![A-Z])'), new))
        else:
            rules.append((re.compile(START + re.escape(old) + r'(?![a-z])'), new))

    def rename(text: str) -> str:
        for keep, holder in holders:
            text = text.replace(keep, holder)
        for rx, new in rules:
            text = rx.sub(new, text)
        for keep, holder in holders:
            text = text.replace(holder, keep)
        return text

    return rename


def split_patch(patch: str) -> list[tuple[str, str]]:
    """Split a unified diff into (path, section) pairs, one per file."""
    sections, current, path = [], [], None
    lines = patch.splitlines(keepends=True)
    for i, line in enumerate(lines):
        starts = line.startswith('diff --git ') or (
            line.startswith('--- ') and i + 1 < len(lines) and lines[i + 1].startswith('+++ ')
            and not (current and current[-1].startswith('diff --git ')))
        if starts and current:
            sections.append((path, ''.join(current)))
            current, path = [], None
        current.append(line)
        if line.startswith('+++ '):
            target = line[4:].strip().split('\t')[0]
            path = target[2:] if target.startswith('b/') else target
        elif line.startswith('--- ') and path is None:
            source = line[4:].strip().split('\t')[0]
            if source != '/dev/null':
                path = source[2:] if source.startswith('a/') else source
    if current:
        sections.append((path, ''.join(current)))
    return sections


def transform_patch(patch: str, rename) -> tuple[str, list[str]]:
    kept, dropped = [], []
    for path, section in split_patch(patch):
        if path and REMOVE.search(path):
            dropped.append(path)
        else:
            kept.append(''.join(rename(line) for line in section.splitlines(keepends=True)))
    return ''.join(kept), dropped


def is_text(data: bytes) -> bool:
    if b'\0' in data:
        return False
    try:
        data.decode('utf-8')
        return True
    except UnicodeDecodeError:
        return False


def main() -> int:
    tgz, tasks_jsonl, task_id, out = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
    mess = '--mess' in sys.argv[5:]
    task = next(t for t in map(json.loads, tasks_jsonl.open()) if t['instance_id'] == task_id)
    alias_repo, prefix, pairs = ALIASES[task['repo']]
    rename = make_renamer(pairs, PROTECT.get(task['repo'], ()))
    new_id = f"{prefix}_{task_id.split('_')[-1]}"

    with tempfile.TemporaryDirectory() as td:
        src, dst = Path(td) / 'src', Path(td) / 'dst'
        src.mkdir()
        with tarfile.open(tgz) as tf:
            tf.extractall(src, filter='data')
        removed, renamed_files, text_files = [], 0, 0
        for path in sorted(p for p in src.rglob('*') if p.is_file() or p.is_symlink()):
            rel = path.relative_to(src).as_posix()
            if rel.startswith('.git/') or rel == '.git':
                continue
            if REMOVE.search(rel):
                removed.append(rel)
                continue
            new_rel = '/'.join(rename(part) for part in rel.split('/'))
            target = dst / new_rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if path.is_symlink():
                continue
            data = path.read_bytes()
            if is_text(data):
                text_files += 1
                new_text = ''.join(rename(line) for line in data.decode('utf-8').splitlines(keepends=True))
                renamed_files += new_text != data.decode('utf-8')
                target.write_bytes(new_text.encode('utf-8'))
            else:
                target.write_bytes(data)
            shutil.copymode(path, target)

        planted = []
        if mess:
            touched = {path for path, _ in split_patch(task['test_patch']) + split_patch(task['patch'])}
            for rel, text in MESS.items():
                assert rel not in touched and not (dst / rel).exists() and (dst / rel).parent.is_dir(), rel
                (dst / rel).write_text(text)
                planted.append(rel)

        # Any spelling of an original name the fixed rules missed (FastApi, rICH...), outside the
        # protected strings: a count per file and a few sample lines.
        # Names glued to other letters count too (ahttpx), except a few English words.
        names = sorted({old for old, _ in pairs if ' ' not in old and '/' not in old and '.' not in old}, key=str.lower)
        any_case = re.compile('|'.join(re.escape(n) for n in names), re.I)
        word_at = lambda line, m: re.search(r'[A-Za-z0-9_]*\Z', line[:m.start()]).group() + m.group() + \
            re.match(r'[A-Za-z0-9_]*', line[m.end():]).group()
        leftovers, samples = {}, []
        for path in sorted(p for p in dst.rglob('*') if p.is_file()):
            try:
                text = path.read_text(encoding='utf-8')
            except (UnicodeDecodeError, OSError):
                continue
            for keep in PROTECT.get(task['repo'], ()):
                text = text.replace(keep, '')
            hits = [line.strip()[:120] for line in text.splitlines()
                    if any(word_at(line, m).lower() not in ENGLISH for m in any_case.finditer(line))]
            if hits:
                leftovers[path.relative_to(dst).as_posix()] = len(hits)
                samples += hits[:2]

        env = {'GIT_AUTHOR_NAME': 'Developer', 'GIT_AUTHOR_EMAIL': 'dev@example.com',
               'GIT_COMMITTER_NAME': 'Developer', 'GIT_COMMITTER_EMAIL': 'dev@example.com',
               'GIT_AUTHOR_DATE': '2026-01-01T00:00:00Z', 'GIT_COMMITTER_DATE': '2026-01-01T00:00:00Z',
               'PATH': '/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin', 'HOME': td}
        git = lambda *a: subprocess.run(['git', *a], cwd=dst, env=env, check=True, capture_output=True, text=True).stdout
        git('init', '-q', '-b', 'main')
        # Without this, a big commit starts a detached gc that repacks .git while the tarball is written.
        git('config', 'gc.auto', '0')
        git('add', '-A')
        git('commit', '-q', '-m', 'Initial commit')
        base_commit = git('rev-parse', 'HEAD').strip()

        (out / 'snapshots').mkdir(parents=True, exist_ok=True)
        with tarfile.open(out / 'snapshots' / f'{new_id}.tgz', 'w:gz') as tf:
            tf.add(dst, arcname='.')

    patch, dropped_patch = transform_patch(task['patch'], rename)
    test_patch, dropped_tests = transform_patch(task['test_patch'], rename)
    new_task = dict(task, instance_id=new_id, repo=alias_repo, base_commit=base_commit,
                    problem_statement=rename(task['problem_statement']),
                    hints_text=rename(task.get('hints_text') or ''), patch=patch, test_patch=test_patch)
    for folder in ('tasks', 'reports'):
        (out / folder).mkdir(parents=True, exist_ok=True)
    (out / 'tasks' / f'{new_id}.json').write_text(json.dumps(new_task, ensure_ascii=False) + '\n')
    report = dict(original=task_id, disguised=new_id, repo=task['repo'], alias=alias_repo, base_commit=base_commit,
                  text_files=text_files, files_changed_by_renaming=renamed_files, removed=removed,
                  patch_hunks_dropped=dropped_patch, test_patch_hunks_dropped=dropped_tests,
                  issue_changed=new_task['problem_statement'] != task['problem_statement'],
                  planted=planted, leftover_lines=sum(leftovers.values()), leftover_files=leftovers, leftover_samples=samples[:20])
    (out / 'reports' / f'{new_id}.json').write_text(json.dumps(report, indent=1) + '\n')
    print(f"{task_id} -> {new_id}: {renamed_files} of {text_files} text files renamed, {len(removed)} files removed, "
          f"patch hunks dropped {dropped_patch}, test hunks dropped {dropped_tests}, "
          f"{sum(leftovers.values())} leftover lines in {len(leftovers)} files")
    return 0


if __name__ == '__main__':
    sys.exit(main())
