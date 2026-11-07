"""Replay the toolkit on saved patches (experiment 02 plan, tasks 2.4 and 2.5).

    python3 replay.py --snapshots DIR --tasks tasks.jsonl --agent-runs runs.jsonl \
        --task-list dev-set-30.txt [--labels labels.json] --out replay.json

Static parts only, so it needs no task dependencies:

- check (static): applies experiment 01's agent patch to each task's snapshot and runs
  check.py's compile and new-undefined-name steps. Import and test steps need the task's
  packages, so the Kaggle check-mode notebook covers them.
- twins: applies only the first source file of the reference patch, runs twins.py, and
  counts how many of the reference's other source files it names (recall).
- history: commits reachable from HEAD in each snapshot.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'vendor'))

from check import new_undefined  # noqa: E402
from g4t_common import changed_source_files, is_test_path  # noqa: E402


def split_patch(patch: str) -> list[tuple[str, str]]:
    """(path, diff text) per file. Handles git diffs and bare ---/+++ diffs (the task patches)."""
    lines = patch.splitlines(keepends=True)
    starts = []
    for i, line in enumerate(lines):
        if line.startswith('diff --git '):
            starts.append(i)
        elif (line.startswith('--- ') and i + 1 < len(lines) and lines[i + 1].startswith('+++ ')
              and not (i and lines[i - 1].startswith(('index ', 'diff --git ', 'new file', 'deleted file', 'similarity', 'rename', 'old mode', 'new mode')))):
            starts.append(i)
    out = []
    for a, b in zip(starts, starts[1:] + [len(lines)]):
        chunk = ''.join(lines[a:b])
        m = re.search(r'^\+\+\+ (?:b/)?(\S+)', chunk, flags=re.M)
        if m and m.group(1) != '/dev/null':
            out.append((m.group(1), chunk))
        else:
            m = re.search(r'^--- (?:a/)?(\S+)', chunk, flags=re.M)
            if m:
                out.append((m.group(1), chunk))
    return out


def unpack(snapshot: Path, dest: Path) -> Path:
    with tarfile.open(snapshot) as tf:
        tf.extractall(dest, filter='data')
    gits = sorted(dest.rglob('.git'), key=lambda p: len(p.parts))
    repo = gits[0].parent if gits else dest
    for cmd in (['git', 'config', 'user.email', 'r@r'], ['git', 'config', 'user.name', 'r'],
                ['git', 'add', '-A'], ['git', 'commit', '-q', '--allow-empty', '-m', 'replay baseline']):
        subprocess.run(cmd, cwd=repo, capture_output=True)
    return repo


def apply(repo: Path, diff: str) -> bool:
    """Apply as the grader does: several methods in turn (saved patches lack a final newline)."""
    if not diff.endswith('\n'):
        diff += '\n'
    for cmd in (['git', 'apply', '--whitespace=nowarn', '-'],
                ['git', 'apply', '--recount', '--whitespace=nowarn', '-'],
                ['patch', '-p1', '--forward', '--batch', '--fuzz=3']):
        res = subprocess.run(cmd, cwd=repo, input=diff, text=True, capture_output=True)
        if res.returncode == 0:
            return True
        subprocess.run(['git', 'checkout', '--', '.'], cwd=repo, capture_output=True)
    return False


def static_check(repo: Path) -> tuple[str, list[str]]:
    problems = []
    for rel in changed_source_files(repo):
        try:
            compile((repo / rel).read_text(encoding='utf-8', errors='replace'), rel, 'exec')
        except SyntaxError as exc:
            problems.append(f'syntax error {rel}:{exc.lineno}')
            continue
        problems += new_undefined(repo, rel)
    return ('CHECK FAIL' if problems else 'CHECK PASS (static)'), problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--snapshots', required=True, type=Path)
    ap.add_argument('--tasks', required=True, type=Path)
    ap.add_argument('--agent-runs', required=True, type=Path)
    ap.add_argument('--task-list', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()

    tasks = {t['instance_id']: t for t in (json.loads(x) for x in args.tasks.read_text().splitlines() if x.strip())}
    runs = {r['id']: r for r in (json.loads(x) for x in args.agent_runs.read_text().splitlines() if x.strip())}
    ids = args.task_list.read_text().split()
    rows = []
    for tid in ids:
        task, run = tasks[tid], runs.get(tid, {})
        row = {'task': tid, 'resolved': run.get('resolved')}
        with tempfile.TemporaryDirectory() as td:
            repo = unpack(args.snapshots / f'{tid}.tgz', Path(td) / 'a')
            row['history_commits'] = int(subprocess.run(['git', 'rev-list', '--count', 'HEAD'], cwd=repo,
                                                        capture_output=True, text=True).stdout.strip() or 0) - 1
            patch = run.get('patch') or ''
            if patch.strip():
                row['agent_patch_applies'] = apply(repo, patch)
                if row['agent_patch_applies']:
                    row['check_static'], row['check_problems'] = static_check(repo)
        with tempfile.TemporaryDirectory() as td:
            repo = unpack(args.snapshots / f'{tid}.tgz', Path(td) / 'b')
            source = [(p, d) for p, d in split_patch(task['patch']) if p.endswith('.py') and not is_test_path(p)]
            row['reference_source_files'] = [p for p, _ in source]
            if len(source) >= 2 and apply(repo, source[0][1]):
                env = dict(os.environ, PWD=str(repo))
                out = subprocess.run([sys.executable, str(HERE / 'twins.py')], cwd=repo, env=env,
                                     capture_output=True, text=True, timeout=600).stdout
                others = [p for p, _ in source[1:]]
                found = [p for p in others if p in out]
                row['twins'] = {'given': source[0][0], 'others': others, 'found': found,
                                'verdict': out.strip().splitlines()[-1] if out.strip() else ''}
        rows.append(row)
        print(json.dumps(row)[:300], flush=True)
    args.out.write_text(json.dumps(rows, indent=1) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
