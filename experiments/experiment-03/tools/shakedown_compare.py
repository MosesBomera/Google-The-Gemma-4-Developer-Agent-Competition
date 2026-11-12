"""Compare a six-task run with B's disguised run on the same tasks: issue arrival, breakage, time per call.

    python3 -I tools/shakedown_compare.py NEW_AGENT_DIR B_AGENT_DIR

Both folders are run outputs' agent/ folders, holding runs.jsonl and llm_calls/TASK.jsonl. Used for E10.
"""
import json, sys
from pathlib import Path
c8, b = Path(sys.argv[1]), Path(sys.argv[2])
def load(agent):
    runs = {r['id']: r for r in map(json.loads, open(agent / 'runs.jsonl')) if r}
    out = {}
    for tid, r in runs.items():
        calls = sorted((json.loads(l) for l in open(agent / 'llm_calls' / f'{tid}.jsonl') if l.strip()), key=lambda c: c['t'])
        out[tid] = dict(run=r, n=len(calls), model=sum(c['seconds'] for c in calls),
                        toks=sum(c.get('completion_tokens') or 0 for c in calls),
                        first=calls[0].get('prompt_tokens'), maxp=max(c.get('prompt_tokens') or 0 for c in calls),
                        reasoning=sum(c.get('reasoning_chars') or 0 for c in calls))
    return out
C, B = load(c8), load(b)
ids = list(C)
tot = {'C': [0, 0, 0, 0], 'B': [0, 0, 0, 0]}
print(f"{'task':<18} {'solved C8/B':<12} {'agent C8/B':<14} {'s/call C8/B':<14} {'tok/call C8/B':<15} {'first prompt C8/B (diff)':<28} patch C8/B   err")
for t in ids:
    c, bb = C[t], B[t]
    for k, d in (('C', c), ('B', bb)):
        tot[k][0] += d['model']; tot[k][1] += d['n']; tot[k][2] += d['toks']; tot[k][3] += d['run']['agent_seconds']
    print(f"{t:<18} {str(c['run']['resolved'])[0]}/{str(bb['run']['resolved'])[0]:<10} {c['run']['agent_seconds']:5.0f}/{bb['run']['agent_seconds']:<8.0f} "
          f"{c['model']/c['n']:5.1f}/{bb['model']/bb['n']:<8.1f} {c['toks']/c['n']:5.0f}/{bb['toks']/bb['n']:<9.0f} "
          f"{c['first']}/{bb['first']} (+{c['first']-bb['first']}){'':<8} {len(c['run']['patch'] or ''):>5}/{len(bb['run']['patch'] or ''):<6} {str(c['run'].get('agent_error') or '')[:40]}")
for k in ('C', 'B'):
    m, n, toks, ag = tot[k]
    print(f"{k}: model {m/n:.2f} s/call, {toks/n:.0f} tokens/call, {n} calls, mean agent {ag/len(ids):.0f} s")
print(f"C8 vs B, model s/call: {100*(tot['C'][0]/tot['C'][1])/(tot['B'][0]/tot['B'][1]) - 100:+.1f}%")
