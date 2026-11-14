"""Run-to-run noise from paired dev runs, and what B's time-capped runs looked like.

    python3 -I tools/paired_noise.py TAXONOMY_CSV B_RUNS_JSONL D3_RUNS_JSONL

TAXONOMY_CSV is runs/taxonomy/unsolved-150.csv; the runs files are the disguised B and D3 runs (E6). Used for E9.
"""
import csv, json, sys, math
from collections import defaultdict
tax, b_runs, d3_runs = sys.argv[1:4]
ALIAS = {'quickserve': 'fastapi', 'tessel': 'rich', 'fetchkit': 'requests', 'netio': 'httpx'}
def orig(t):
    p, n = t.split('_'); return f'{ALIAS.get(p, p)}_{n}'
unsolved = defaultdict(set)
rows = list(csv.DictReader(open(tax)))
for r in rows:
    unsolved[r['run']].add(orig(r['task']))
print('runs in taxonomy:', sorted(unsolved))
b = {orig(x['id']): x for x in map(json.loads, open(b_runs)) if x}
d3 = {orig(x['id']): x for x in map(json.loads, open(d3_runs)) if x}
tasks = sorted(b)
def solved(run): return {t for t in tasks if t not in unsolved[run]}
pairs = [('D3', 'D3-disguised'), ('B-disguised', 'D3-disguised'), ('D3', 'B-disguised'), ('D', 'D2'), ('D2', 'D3')]
for a, c in pairs:
    if a in unsolved and c in unsolved:
        sa, sc = solved(a), solved(c)
        disc = len(sa ^ sc)
        d58 = disc * 58 / 30
        print(f'{a:>12} vs {c:<12}: solved {len(sa)} and {len(sc)}, discordant {disc} of 30 -> sd of a 58-task difference about {math.sqrt(d58):.1f}, of one draw about {math.sqrt(d58/2):.1f}')
print()
for t in tasks:
    x = b[t]
    if x.get('agent_error'):
        tr = [r for r in rows if r['run'] == 'B-disguised' and orig(r['task']) == t]
        tr = tr[0] if tr else {}
        print(f"B capped {t:<16} calls {x['tool_calls_used']:>2}  where={tr.get('where')}  failure={tr.get('failure')}  gold_files={tr.get('gold_files')} patch_files={tr.get('patch_files')}  tests failed/passed {tr.get('tests_failed')}/{tr.get('tests_passed')}")
ag = [x['agent_seconds'] for x in b.values()]
print(f"\nB-disguised mean agent {sum(ag)/len(ag):.0f}s; solved runs ended by {max(x['agent_seconds'] for x in b.values() if x['resolved']):.0f}s at the latest")
ag3 = [x['agent_seconds'] for x in d3.values()]
print(f"D3-disguised mean agent {sum(ag3)/len(ag3):.0f}s, capped {sum(1 for x in d3.values() if x.get('agent_error'))}")
