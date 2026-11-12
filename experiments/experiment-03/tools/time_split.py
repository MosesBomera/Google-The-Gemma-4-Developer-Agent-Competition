"""Split each task's agent time into model time and the gaps between model calls (tool and harness time).

    python3 -I tools/time_split.py AGENT_DIR

AGENT_DIR is a run's agent/ output folder, holding runs.jsonl and llm_calls/TASK.jsonl. Used for E9.
"""
import json, sys
from pathlib import Path
agent = Path(sys.argv[1])
runs = {r['id']: r for r in map(json.loads, open(agent / 'runs.jsonl')) if r}
tot_m = tot_g = 0
rows = []
for tid, run in runs.items():
    calls = [json.loads(l) for l in open(agent / 'llm_calls' / f'{tid}.jsonl') if l.strip()]
    calls.sort(key=lambda c: c['t'])
    model = sum(c['seconds'] for c in calls)
    gaps = []
    for a, b in zip(calls, calls[1:]):
        g = b['t'] - (a['t'] + a['seconds'])
        cmd = (a.get('tool_calls') or [{}])[0]
        gaps.append((g, cmd.get('name', ''), str(cmd.get('arguments', ''))[:90]))
    span = calls[-1]['t'] + calls[-1]['seconds'] - calls[0]['t']
    gap = sum(g for g, *_ in gaps)
    toks = sum(c.get('completion_tokens') or 0 for c in calls)
    rows.append((run['agent_seconds'], tid, run['resolved'], len(calls), model, gap, toks, max(gaps, default=(0, '', '')), str(run.get('agent_error') or '')))
    tot_m += model; tot_g += gap
rows.sort()
for a, tid, ok, n, m, g, toks, big, err in rows:
    print(f"{tid:<20} {'S' if ok else ' '} agent={a:5.0f} llm={n:>2} model={m:5.0f}s ({m/n:4.1f}/call, {toks/n:5.0f} tok/call) gaps={g:5.0f}s  biggest gap {big[0]:5.1f}s after {big[1]} {big[2][:60]!r} {'CAP' if err else ''}")
print(f'\ntotal model {tot_m:.0f}s, gaps {tot_g:.0f}s, model share {tot_m/(tot_m+tot_g):.0%}')
