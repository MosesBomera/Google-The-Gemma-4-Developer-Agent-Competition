"""Disguise one task: rename the project everywhere, strip what names it, squash its history.

    python3 -I disguise.py SNAPSHOT_TGZ TASKS_JSONL TASK_ID OUT_DIR

Writes, under OUT_DIR:
- snapshots/<NEW_ID>.tgz: the repository with every name of the project replaced, identifying
  files removed (READMEs, changelogs, docs, licence, CI config) and the git history squashed to
  one commit by a neutral author;
- tasks/<NEW_ID>.json: the task with the issue, hints, reference patch and test patch passed
  through the same renaming, hunks for removed files dropped, repo set to the alias and
  base_commit set to the squashed commit;
- reports/<NEW_ID>.json: what was renamed and removed.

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
        ('rich', 'tessel'), ('Rich', 'Tessel'), ('RICH', 'TESSEL'),
    ]),
    'fastapi/fastapi': ('northwind/quickserve', 'quickserve', [
        ('Sebastián Ramírez', 'J. Lopez'), ('Sebastian Ramirez', 'J. Lopez'), ('tiangolo', 'jlopez'),
        ('FastAPI', 'QuickServe'), ('Fastapi', 'Quickserve'), ('fastapi', 'quickserve'), ('FASTAPI', 'QUICKSERVE'),
    ]),
    'psf/requests': ('harbor/fetchkit', 'fetchkit', [
        ('Kenneth Reitz', 'R. Okafor'), ('kennethreitz', 'rokafor'), ('psf/requests', 'harbor/fetchkit'),
        ('requests', 'fetchkit'), ('Requests', 'Fetchkit'), ('REQUESTS', 'FETCHKIT'),
    ]),
    'encode/httpx': ('meridian/netio', 'netio', [
        ('Tom Christie', 'P. Novak'), ('encode/httpx', 'meridian/netio'),
        ('httpx', 'netio'), ('HTTPX', 'NETIO'), ('Httpx', 'Netio'),
    ]),
}

# Exact strings left unrenamed because a test pins a checksum computed from them. rich's SVG
# export hashes its title (default "Rich") into every element id, and test_console.py stores
# the expected ids, so renaming the title breaks two tests that the task doesn't touch.
PROTECT = {
    'Textualize/rich': ['title: str = "Rich"', '>Rich</text>'],
}

# Files and folders that name the project and that no test should need. docs_src stays: it is code.
REMOVE = re.compile(
    r'^(README[^/]*|CHANGELOG[^/]*|CHANGES[^/]*|HISTORY[^/]*|CONTRIBUTORS[^/]*|CONTRIBUTING[^/]*|AUTHORS[^/]*|'
    r'CODE_OF_CONDUCT[^/]*|SECURITY[^/]*|FAQ[^/]*|LICENSE[^/]*|NOTICE[^/]*|CITATION[^/]*|mkdocs[^/]*\.ya?ml|'
    r'\.readthedocs\.ya?ml|\.pre-commit-config\.yaml|\.faq|\.github|docs|imgs|assets)(/|$)'
)


def make_renamer(pairs, protect=()):
    rules = []
    holders = [(text, f'\0KEEP{i}\0') for i, text in enumerate(protect)]
    for old, new in pairs:
        if ' ' in old or '/' in old:
            rules.append((re.compile(re.escape(old)), new))
        elif old.isupper():
            rules.append((re.compile(r'(?<![A-Za-z])' + re.escape(old) + r'(?![A-Z])'), new))
        else:
            rules.append((re.compile(r'(?<![A-Za-z])' + re.escape(old) + r'(?![a-z])'), new))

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

        env = {'GIT_AUTHOR_NAME': 'Developer', 'GIT_AUTHOR_EMAIL': 'dev@example.com',
               'GIT_COMMITTER_NAME': 'Developer', 'GIT_COMMITTER_EMAIL': 'dev@example.com',
               'GIT_AUTHOR_DATE': '2026-01-01T00:00:00Z', 'GIT_COMMITTER_DATE': '2026-01-01T00:00:00Z',
               'PATH': '/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin', 'HOME': td}
        git = lambda *a: subprocess.run(['git', *a], cwd=dst, env=env, check=True, capture_output=True, text=True).stdout
        git('init', '-q', '-b', 'main')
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
                  issue_changed=new_task['problem_statement'] != task['problem_statement'])
    (out / 'reports' / f'{new_id}.json').write_text(json.dumps(report, indent=1) + '\n')
    print(f"{task_id} -> {new_id}: {renamed_files} of {text_files} text files renamed, {len(removed)} files removed, "
          f"patch hunks dropped {dropped_patch}, test hunks dropped {dropped_tests}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
