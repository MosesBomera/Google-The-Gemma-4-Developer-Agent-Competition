"""Count tool-use patterns that waste calls (report.md, section 4).

    python3 -I tools/run_command_patterns.py AGENT_DIR [AGENT_DIR ...]

Counts run_command errors, grep with no match, pytest runs, python -c probes, read_file calls without a
clean range, failed edits, and adjacent pairs of calls that one command could do (grep then read,
edit then verify, two probes in a row).
"""
import json,sys,glob,re,collections
C=collections.Counter(); ex=collections.defaultdict(list); ntask=0; ncalls=0
def obs(s):
    o=s.get('observation'); return o.get('content','') if isinstance(o,dict) else ''
for d in sys.argv[1:]:
  for f in sorted(glob.glob(d+'/traces/*.json')):
    ntask+=1; t=f.split('trace_')[1][:-5]
    calls=[]
    for s in json.load(open(f))['steps']:
        for tc in s.get('tool_calls') or []:
            if tc['function_name'] in('get_status','submit_patch'): continue
            calls.append((tc['function_name'],tc.get('arguments') or {},obs(s)))
    ncalls+=len(calls)
    for i,(n,a,o) in enumerate(calls):
        c=a.get('command','')
        try: oj=json.loads(o)
        except Exception: oj={}
        if n=='run_command':
            C['run_command']+=1
            if oj.get('status')=='error': C['rc status error']+=1
            if re.match(r'\s*(grep|rg)\b',c) and oj.get('status')=='error' and not (oj.get('stdout') or '').strip() and 'exit' in o and '"exit_code": 1' in o: C['grep no-match -> error']+=1
            out=(oj.get('stdout') or '')+(oj.get('details') or '' if isinstance(oj.get('details'),str) else '')
            if len(o)>=4900 or 'truncated' in o.lower(): C['output truncated']+=1; ex['trunc'].append((t,c[:80]))
            if re.search(r'\bpytest\b',c):
                C['pytest runs']+=1
                if not re.search(r'tail|head|-q|-x',c): C['pytest unfiltered']+=1
                if re.search(r'tests?/?\s*$|pytest\s*$|pytest -q\s*$',c.split('|')[0].strip()): C['pytest whole suite']+=1
            if re.search(r'python3? -c',c): C['python -c']+=1
        if n=='read_file':
            C['read_file']+=1
            if 'start_line' not in a or 'end_line' not in a: C['read_file no clean range']+=1
        if n=='edit_file':
            C['edit_file']+=1
            if oj.get('status')=='error': C['edit_file failed']+=1; ex['editfail'].append((t,str(oj.get('error_message') or oj)[:120]))
        if i+1<len(calls):
            n2,a2,o2=calls[i+1]; c2=a2.get('command','')
            # mergeable pairs
            if n=='run_command' and re.match(r'\s*grep',c) and n2=='read_file': C['grep -> read_file next']+=1
            if n=='read_file' and n2=='read_file' and a.get('filepath')==a2.get('filepath'): C['read same file twice in a row']+=1
            if ('EDIT APPLIED' in c or n=='edit_file') and (re.search(r'pytest|python3? -c|python3? \S+\.py',c2)): C['edit -> verify next (mergeable)']+=1
            if re.search(r'cat <<.*> *\S+\.py',c) and not re.search(r'python',c) and re.search(r'python3? \S+\.py',c2): C['write script -> run next (mergeable)']+=1
            if re.search(r'python3? -c',c) and re.search(r'python3? -c',c2): C['python -c twice in a row']+=1
            if re.match(r'\s*git (diff|status)',c) and re.match(r'\s*git (diff|status)',c2): C['git diff/status twice in a row']+=1
print('task runs',ntask,'counted calls',ncalls)
for k,v in C.most_common(): print(f'{v:5}  {k}')
print('\nedit_file failures:'); [print('  ',x) for x in ex['editfail'][:10]]
print('truncated examples:'); [print('  ',x) for x in ex['trunc'][:8]]
