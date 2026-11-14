"""Pick experiment 04's local test set: public tasks the agent sometimes solves, and only those.

    python3 tools/select_swing_set.py     (run from experiments/experiment-04/)

writes dev-set-swing-N.txt and reference/swing-candidates.csv (every public task, its numbers, and why it
is in or out).

Why these tasks. A task the agent always solves, or never solves, comes out the same for every bundle, so
it costs GPU time and tells two bundles apart no better than leaving it out. Only tasks with mixed results
can show a difference.

Two sources of pass rates:
- our own seven 30-task runs on dev-30 (experiment 01; experiment 02's B, D, D2 and D3; experiment 03's
  disguised B and D3, mapped back to the original task names);
- the repair record's ten-run map of 110 public tasks (writeup 126068, Kaggle dataset
  jasonkrijgsman/gemma4-repair-record, Apache 2.0; its pass counts are copied in reference/repair-record/).

On the 16 dev-30 tasks that have both, the map's 0 of 10 went with our 0 to 1 of 7, its 1 to 2 of 10 with
our 1 to 4 of 7, and its 3 to 8 of 10 mostly with our 6 or 7 of 7. Our lineage solves more of the easier
tasks than the map's agent, so the rule takes the map's lower band.

The rule, fixed before any experiment 04 run:
- A. dev-30 tasks that our seven runs solved 1 to 6 times;
- B. every other public task the map solved 1 to 4 times in 10, unless our sandbox already failed its
  reference patch.
Tasks in B that our sandbox has not yet graded must pass check mode (no-op patch fails, reference patch
passes) before the first agent run; any that fail are dropped and recorded in report.md.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
EXPERIMENTS = HERE.parent
TASKS = EXPERIMENTS.parent / 'data' / 'tasks.jsonl'
MAP = HERE / 'reference' / 'repair-record' / 'map-pass-counts.csv'

OUR_RUNS = [
    'experiment-01/runs/dev-30/metrics.csv',
    'experiment-02/runs/b-pace/metrics.csv',
    'experiment-02/runs/d-toolkit/metrics.csv',
    'experiment-02/runs/d2-toolkit/metrics.csv',
    'experiment-02/runs/d3-toolkit/metrics.csv',
    'experiment-03/runs/b-pace-disguised/outcomes.csv',
    'experiment-03/runs/d3-toolkit-disguised/outcomes.csv',
]
ALIAS = {'quickserve': 'fastapi', 'tessel': 'rich', 'fetchkit': 'requests', 'netio': 'httpx'}

# Sandbox evidence from earlier check-mode runs (no-op fails, reference passes).
CHECKED_DEV30 = EXPERIMENTS / 'experiment-03' / 'dev-set-30.txt'
CHECKED_LARGE = EXPERIMENTS / 'experiment-03' / 'dev-set-large-37.txt'
LARGE_ALL = EXPERIMENTS / 'experiment-03' / 'dev-set-large-48.txt'   # the 11 not in large-37 failed the check
# Experiment 01's check replaced these: the reference patch fails on newer Pygments colours.
FAILED_EXP01 = {'rich_3064', 'rich_3296', 'rich_4079'}

OURS_BAND = (1, 6)    # of 7
MAP_BAND = (1, 4)     # of 10


def fix_size(patch: str) -> tuple[int, int]:
    files, lines = set(), 0
    for line in patch.splitlines():
        if line.startswith('+++ b/'):
            files.add(line[6:])
        elif line.startswith(('+', '-')) and not line.startswith(('+++', '---')):
            lines += 1
    return len(files), lines


def words(path: Path) -> set[str]:
    return set(path.read_text().split())


def main() -> int:
    tasks = {}
    for line in TASKS.read_text().splitlines():
        t = json.loads(line)
        tasks[t['instance_id']] = t
    mapped = {r['task']: (int(r['passes']), int(r['of_runs'])) for r in csv.DictReader(MAP.open())}

    ours = defaultdict(lambda: [0, 0])
    for rel in OUR_RUNS:
        rows = list(csv.DictReader((EXPERIMENTS / rel).open()))
        assert len(rows) == 30, f'{rel}: {len(rows)} rows'
        for r in rows:
            prefix, num = r['task'].split('_')
            tid = f'{ALIAS.get(prefix, prefix)}_{num}'
            ours[tid][0] += r['resolved'] == 'True'
            ours[tid][1] += 1

    dev30, large37 = words(CHECKED_DEV30), words(CHECKED_LARGE)
    failed = (words(LARGE_ALL) - large37) | FAILED_EXP01

    out, picked = [], []
    for tid in sorted(tasks):
        files, lines = fix_size(tasks[tid]['patch'])
        m, o = mapped.get(tid), ours.get(tid)
        sandbox = 'checked' if tid in dev30 | large37 else 'failed' if tid in failed else 'unchecked'
        if tid in dev30:
            take = o is not None and OURS_BAND[0] <= o[0] <= OURS_BAND[1]
            why = f'A: ours {o[0]} of {o[1]}' if take else f'out: ours {o[0]} of {o[1]}'
        elif m is None:
            take, why = False, 'out: no pass rate'
        elif sandbox == 'failed':
            take, why = False, 'out: our sandbox failed its reference patch'
        else:
            take = MAP_BAND[0] <= m[0] <= MAP_BAND[1]
            why = f'B: map {m[0]} of {m[1]}' if take else f'out: map {m[0]} of {m[1]}'
        if take:
            picked.append(tid)
        out.append({'task': tid, 'repo': tasks[tid]['repo'], 'fix_files': files, 'fix_lines': lines,
                    'map_passes': f'{m[0]}/{m[1]}' if m else '', 'our_passes': f'{o[0]}/{o[1]}' if o else '',
                    'sandbox': sandbox, 'selected': int(take), 'reason': why})

    with (HERE / 'reference' / 'swing-candidates.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    dest = HERE / f'dev-set-swing-{len(picked)}.txt'
    dest.write_text('\n'.join(picked) + '\n')

    rows = {r['task']: r for r in out}
    print(f'{dest.name}: {len(picked)} tasks')
    for tid in picked:
        r = rows[tid]
        print(f"  {tid:16} {r['reason']:16} sandbox {r['sandbox']:9} fix {r['fix_files']} file(s), {r['fix_lines']} lines")
    need = [t for t in picked if rows[t]['sandbox'] == 'unchecked']
    print(f'{len(need)} need check mode first: {" ".join(need)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
