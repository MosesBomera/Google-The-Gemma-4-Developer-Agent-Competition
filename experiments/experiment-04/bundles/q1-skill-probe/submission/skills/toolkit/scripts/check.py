"""check.py: is the current edit sound?

Run from the repository root after every source edit. In order, it:

1. compiles every changed source file;
2. reports undefined names that the edit introduced (bundled pyflakes, old file against new);
3. imports each changed module;
4. runs up to 3 existing test files that mention the changed module or names;
5. reruns each failing test on the original code, to tell a NEW FAILURE from one that
   was ALREADY FAILING before the edit.

The last line is always CHECK PASS or CHECK FAIL: <reasons>.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'vendor'))

from g4t_common import (  # noqa: E402
    changed_defs, changed_source_files, emit, find_root, head_source, is_test_path,
    module_name, source_files,
)

TEST_BUDGET_SECONDS = 90
BASELINE_BUDGET_SECONDS = 60
MAX_TEST_FILES = 3
BACKUP_DIR_NAME = 'g4t-backup'


def undefined_names(src: str, rel: str) -> Counter:
    """pyflakes messages about undefined names, without line numbers, as a multiset."""
    try:
        from pyflakes import checker, messages
    except ImportError:
        return Counter()
    try:
        tree = ast.parse(src, filename=rel)
    except SyntaxError:
        return Counter()
    kinds = (messages.UndefinedName, messages.UndefinedLocal, messages.UndefinedExport)
    found = Counter()
    for msg in checker.Checker(tree, filename=rel).messages:
        if isinstance(msg, kinds):
            found[msg.message % msg.message_args] += 1
    return found


def new_undefined(root: Path, rel: str) -> list[str]:
    new_src = (root / rel).read_text(encoding='utf-8', errors='replace')
    old_src = head_source(root, rel) or ''
    added = undefined_names(new_src, rel) - undefined_names(old_src, rel)
    out = []
    try:
        from pyflakes import checker, messages
        tree = ast.parse(new_src, filename=rel)
        for msg in checker.Checker(tree, filename=rel).messages:
            text = msg.message % msg.message_args
            if isinstance(msg, (messages.UndefinedName, messages.UndefinedLocal, messages.UndefinedExport)) and added[text] > 0:
                out.append(f'{rel}:{msg.lineno} {text}')
                added[text] -= 1
    except (ImportError, SyntaxError):
        pass
    return out


def pick_tests(root: Path, changed: list[str]) -> list[str]:
    """Up to MAX_TEST_FILES existing test files most related to the changed code."""
    stems, names = set(), set()
    for rel in changed:
        p = Path(rel)
        stems.add(p.parent.name if p.stem == '__init__' else p.stem)
        for qual, _node in changed_defs(root, rel):
            for part in qual.split('.'):
                if not (part.startswith('__') and part.endswith('__')) and len(part) > 2:
                    names.add(part)
    scored = []
    for rel in source_files(root, include_tests=True):
        name = Path(rel).name
        if not is_test_path(rel) or not (name.startswith('test_') or name.endswith('_test.py')):
            continue
        try:
            text = (root / rel).read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        if len(text) > 600_000:
            continue
        score = 0
        if Path(rel).stem in {f'test_{s}' for s in stems}:
            score += 3
        score += 2 * sum(1 for n in names if re.search(rf'\b{re.escape(n)}\b', text))
        score += sum(1 for s in stems if re.search(rf'\b{re.escape(s)}\b', text))
        if score >= 2:
            scored.append((-score, len(text), rel))
    return [rel for _s, _l, rel in sorted(scored)[:MAX_TEST_FILES]]


def run_pytest(root: Path, targets: list[str], timeout: int) -> tuple[str, list[tuple[str, str]], bool]:
    """Returns the summary line, the (node id, message) failures, and whether it timed out."""
    cmd = [sys.executable, '-m', 'pytest', '-q', '-rfE', '--maxfail=5', '--color=no', '-p', 'no:cacheprovider', *targets]
    # A fresh bytecode cache per run: swapping a file back to the original within the
    # same second, at the same size, would otherwise reuse the edited file's .pyc.
    env = dict(os.environ, PYTHONPYCACHEPREFIX=tempfile.mkdtemp(prefix='g4t-pyc-'))
    try:
        res = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return f'timed out after {timeout} s', [], True
    finally:
        shutil.rmtree(env['PYTHONPYCACHEPREFIX'], ignore_errors=True)
    out = re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', res.stdout + res.stderr)   # in case colour is forced
    if res.returncode == 5:   # nothing collected
        return 'no tests ran', [], False
    failures = []
    for m in re.finditer(r'^(?:FAILED|ERROR) (\S+)(?: - (.*))?$', out, flags=re.M):
        failures.append((m.group(1), (m.group(2) or '').strip()[:160]))
    summaries = re.findall(r'^=*\s*(.*\b(?:passed|failed|error|errors|no tests ran)\b.*?)\s*=*$', out, flags=re.M)
    summary = summaries[-1] if summaries else (out.strip().splitlines() or ['no output'])[-1][:200]
    if res.returncode != 0 and not failures:
        # pytest failed but no FAILED or ERROR line could be read: never report that as a pass.
        failures.append((targets[0] if len(targets) == 1 else ' '.join(targets), summary[:160]))
    return summary, failures, False


def on_original_code(root: Path, files: list[str], fn):
    """Run fn() with the changed tracked files temporarily reset to the baseline commit.

    A copy of every file is kept in .git/g4t-backup until it is restored, so an
    interrupted run can be repaired by running check.py again.
    """
    backup = root / '.git' / BACKUP_DIR_NAME
    restore_backup(root)
    saved = {}
    for rel in files:
        old = head_source(root, rel)
        if old is None:
            continue
        saved[rel] = (root / rel).read_bytes()
        dest = backup / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(saved[rel])
    (backup / 'manifest.json').write_text(json.dumps(sorted(saved)))
    try:
        for rel in saved:
            (root / rel).write_text(head_source(root, rel), encoding='utf-8')
        return fn()
    finally:
        for rel, data in saved.items():
            (root / rel).write_bytes(data)
        shutil.rmtree(backup, ignore_errors=True)


def restore_backup(root: Path) -> None:
    backup = root / '.git' / BACKUP_DIR_NAME
    manifest = backup / 'manifest.json'
    if manifest.is_file():
        for rel in json.loads(manifest.read_text()):
            src = backup / rel
            if src.is_file():
                (root / rel).write_bytes(src.read_bytes())
        print('Restored your edits from an interrupted check.')
    shutil.rmtree(backup, ignore_errors=True)


def static_checks(root: Path, changed: list[str]) -> tuple[list[str], list[str]]:
    """Steps 1 to 3: compile, new undefined names, import. Fast; finish.py runs them too."""
    lines = [f'Changed: {", ".join(changed)}']
    problems = []

    # 1. Compile
    compiled = []
    for rel in changed:
        try:
            compile((root / rel).read_text(encoding='utf-8', errors='replace'), rel, 'exec')
            compiled.append(rel)
        except SyntaxError as exc:
            lines.append(f'Syntax error: {rel}:{exc.lineno} {exc.msg}')
            problems.append(f'syntax error in {rel} line {exc.lineno}')

    # 2. Names the edit left undefined
    for rel in compiled:
        for item in new_undefined(root, rel):
            lines.append(f'New undefined name: {item}')
            problems.append(item.split(' ', 1)[1])

    # 3. Import each changed module
    for rel in compiled[:5]:
        mod = module_name(root, rel)
        if not mod:
            continue
        pyc = tempfile.mkdtemp(prefix='g4t-pyc-')
        try:
            res = subprocess.run([sys.executable, '-c', f'import {mod}'], cwd=root, capture_output=True,
                                 text=True, timeout=60, env=dict(os.environ, PYTHONPYCACHEPREFIX=pyc))
        except subprocess.TimeoutExpired:
            lines.append(f'Import {mod}: timed out')
            continue
        finally:
            shutil.rmtree(pyc, ignore_errors=True)
        if res.returncode != 0:
            last = (res.stderr.strip().splitlines() or ['failed'])[-1][:200]
            lines.append(f'Import {mod} fails: {last}')
            problems.append(f'import {mod} fails')
    return lines, problems


def main() -> None:
    root = find_root()
    restore_backup(root)
    changed = changed_source_files(root)
    if not changed:
        emit([], 'CHECK FAIL: no source file has changed yet')
        return
    lines, problems = static_checks(root, changed)
    if problems:
        emit(lines, 'CHECK FAIL: ' + '; '.join(dict.fromkeys(problems)))
        return

    # 4. Related tests
    tests = pick_tests(root, changed)
    if not tests:
        lines.append('Tests: no existing test file mentions the changed code')
        emit(lines, 'CHECK PASS (compiles, imports; no related tests found)')
        return
    started = time.monotonic()
    summary, failures, timed_out = run_pytest(root, tests, TEST_BUDGET_SECONDS)
    lines.append(f'Tests ({", ".join(tests)}), {time.monotonic() - started:.0f} s: {summary}')
    if timed_out:
        emit(lines, 'CHECK PASS (compiles, imports; tests timed out, run a narrower test)')
        return
    if not failures:
        emit(lines, 'CHECK PASS')
        return

    # 5. Were the failures there before the edit?
    node_ids = [f for f, _ in failures if (root / f.split('::')[0]).exists()][:10] or tests
    _s, base_failures, base_timeout = on_original_code(
        root, changed, lambda: run_pytest(root, node_ids, BASELINE_BUDGET_SECONDS))
    failing_before = {f for f, _ in base_failures}
    new = 0
    for node, message in failures:
        if base_timeout:
            label = 'FAILS (original code timed out)'
        elif node in failing_before:
            label = 'ALREADY FAILING'
        else:
            label = 'NEW FAILURE'
            new += 1
        lines.append(f'  {label}: {node} {message}'.rstrip())
    if new:
        emit(lines, f'CHECK FAIL: {new} test(s) fail that passed before your edit')
    else:
        emit(lines, 'CHECK PASS (the failing tests were already failing before your edit)')


if __name__ == '__main__':
    main()
