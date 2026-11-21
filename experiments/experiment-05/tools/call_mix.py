"""Classify every counted tool call in a downloaded run's traces (report.md, section 4).

    python3 -I tools/call_mix.py AGENT_DIR - OUTCOMES_CSV

AGENT_DIR is results/<run>/agent from `kaggle kernels output`. OUTCOMES_CSV is runs/NAME/outcomes.csv.
Prints one row per task (search, read, repro, edit, test, git counts; first edit; whether tests were
looked at) and the totals. get_status and submit_patch are free, so they are left out.
"""
import json,sys,glob,os,re,csv
d=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else None
res={r['task']:r['resolved'] for r in csv.DictReader(open(sys.argv[3]))} if len(sys.argv)>3 else {}
FREE={'get_status','submit_patch'}
def cat(name,a):
    if name=='read_file': return 'read'
    if name in ('edit_file','write_file'): return 'edit'
    c=a.get('command','')
    if 'EDIT APPLIED' in c or re.search(r'sed -i|open\([^)]*["\']w',c) and 'reproduce' not in c: return 'edit'
    if re.search(r'\bpytest\b',c): return 'test'
    if re.search(r'reproduce|python3? -c|python3? /tmp|python3? \S+\.py',c): return 'repro'
    if re.search(r'^\s*git (diff|status|show|log)',c): return 'git'
    if re.search(r'\b(grep|rg|find|ls|tree)\b',c) and not re.search(r'sed -n|cat -n',c): return 'search'
    if re.search(r'sed -n|cat |head|tail|nl ',c): return 'read'
    return 'other'
rows=[]
for f in sorted(glob.glob(d+'/traces/*.json')):
    t=os.path.basename(f)[6:-5]
    steps=json.load(open(f))['steps']
    seq=[];testread=False;errs=0;fails=0;edit_err=0;comp=0
    for s in steps:
        if s.get('source')=='system' and 'summary' in (s.get('message') or '').lower(): comp+=1
        for tc in s.get('tool_calls') or []:
            n=tc['function_name']
            if n in FREE: continue
            a=tc.get('arguments') or {}
            k=cat(n,a); seq.append(k)
            txt=json.dumps(a)
            if re.search(r'tests?/|test_',txt) and k in('read','search'): testread=True
    obs=[]
    for s in steps:
        o=(s.get('observation') or {}).get('content','') if isinstance(s.get('observation'),dict) else ''
        if '"status": "error"' in o: errs+=1
    first_edit=next((i+1 for i,k in enumerate(seq) if k=='edit'),None)
    pre=seq[:first_edit-1] if first_edit else seq
    rows.append(dict(task=t,ok=res.get(t,''),n=len(seq),first_edit=first_edit,
        search=seq.count('search'),read=seq.count('read'),repro=seq.count('repro'),
        repro_before_edit=pre.count('repro'),edit=seq.count('edit'),test=seq.count('test'),
        git=seq.count('git'),other=seq.count('other'),tests_looked=testread,errors=errs,
        seq=''.join({'search':'s','read':'r','repro':'p','edit':'E','test':'T','git':'g','other':'o'}[k] for k in seq)))
w=csv.DictWriter(sys.stdout,fieldnames=rows[0].keys(),delimiter='\t'); w.writeheader(); [w.writerow(r) for r in rows]
tot=lambda k:sum(r[k] for r in rows)
print('\nTOTAL calls',tot('n'),{k:tot(k) for k in ['search','read','repro','edit','test','git','other','errors']})
print('reproduced before first edit in',sum(r['repro_before_edit']>0 for r in rows),'of',len(rows))
print('looked at tests in',sum(r['tests_looked'] for r in rows),'of',len(rows))
print('ran pytest in',sum(r['test']>0 for r in rows),'of',len(rows))
