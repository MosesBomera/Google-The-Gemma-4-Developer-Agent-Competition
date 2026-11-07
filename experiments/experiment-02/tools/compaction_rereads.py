"""Calls after a compaction that exactly repeat a call made before that compaction (arm C's target).

    python3 compaction_rereads.py NAME AGENT_DIR [NAME AGENT_DIR ...]

A repeat is a counted call (not get_status, submit_patch or run_skill_script) made after a
compaction, with the same tool and arguments as a call made before that compaction.
"""
import json, glob, os, sys, collections
FREE = {'get_status', 'submit_patch', 'run_skill_script'}
def run(d):
    total = 0; tasks = {}; kinds = collections.Counter(); per_comp = 0; ncomp = 0
    for f in sorted(glob.glob(d + '/traces/*.json')):
        t = os.path.basename(f)[6:-5]
        cpath = f'{d}/compactions/{t}.jsonl'
        comps = [json.loads(l) for l in open(cpath)] if os.path.exists(cpath) else []
        cuts = sorted(c['last_event_ts'] for c in comps)
        ncomp += len(cuts)
        calls = []
        for s in json.load(open(f))['steps']:
            for c in s.get('tool_calls') or []:
                if c['function_name'] in FREE: continue
                ts = (c.get('extra') or {}).get('timestamp')
                calls.append((ts, c['function_name'], json.dumps(c.get('arguments'), sort_keys=True)))
        n = 0
        for i, (ts, tool, args) in enumerate(calls):
            before = [cut for cut in cuts if ts and cut < ts]
            if not before: continue
            cut = before[-1]
            if any(t2 and t2 <= cut and tool == tl2 and args == a2 for t2, tl2, a2 in calls[:i]):
                n += 1; kinds[tool] += 1
        if n: tasks[t] = n
        total += n
    allcalls = sum(1 for f in glob.glob(d + '/traces/*.json') for s in json.load(open(f))['steps'] for c in s.get('tool_calls') or [] if c['function_name'] not in FREE)
    return total, tasks, kinds, ncomp, allcalls
for name, d in zip(sys.argv[1::2], sys.argv[2::2]):
    total, tasks, kinds, ncomp, allcalls = run(d)
    print(f'{name}: {total} repeat calls in {len(tasks)} tasks ({100*total/allcalls:.1f}% of {allcalls} calls); {ncomp} compactions; by tool {dict(kinds)}')
    print('   ', dict(sorted(tasks.items(), key=lambda x: -x[1])))
