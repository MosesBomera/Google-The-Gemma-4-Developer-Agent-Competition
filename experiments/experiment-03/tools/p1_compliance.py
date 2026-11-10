"""Did P1's coder follow its two new rules? Count pytest runs and issue checks per task.

    python3 -I p1_compliance.py AGENT_DIR [B_METRICS_CSV]

AGENT_DIR holds runs.jsonl and llm_calls/<task>.jsonl. Per task:
- pytest: run_command calls that run pytest or unittest (P1 asks for none);
- checks before / after: run_command calls that run inline Python (python3 -c or a heredoc) or a
  scratch script without writing any file, before and after the first source edit (P1 asks for
  one before and one after). Asserts are not required: the model often just prints;
- first edit: the counted call that first edits a source file: edit_file or write_file on a
  non-scratch path, or inline Python that writes a file outside /tmp;
- scratch files: write_file on a repro or debug script inside the workspace.
B_METRICS_CSV, if given, adds arm B's result and pytest count on the same task.
"""
import csv
import json
import re
import sys
from pathlib import Path

agent = Path(sys.argv[1])
b = {r['task']: r for r in csv.DictReader(open(sys.argv[2]))} if len(sys.argv) > 2 else {}
FREE = {'get_status', 'submit_patch'}
PYTEST = re.compile(r'\bpytest\b|\bunittest\b')
INLINE = re.compile(r'python3?\s+(-c\b|-\s*<<|<<)', re.S)
SCRATCH_RUN = re.compile(r'python3?\s+\S*(repro|reproduce|debug|check|scratch)\S*\.py')
WRITES = re.compile(r"""open\([^)]*['"][wa]['"]|\.write\(|write_text\(|EDIT APPLIED""")
SCRATCH_FILE = re.compile(r'(^|/)(repro|reproduce|debug|check|scratch)[^/]*\.py$')

print('| Task | P1 solved | B solved | P1 pytest runs | B pytest runs | Checks before edit | Checks after edit | First edit call | Scratch files | Calls | Stop |')
print('| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |')
totals = dict(solved=0, b_solved=0, pytest_tasks=0, pre=0, post=0, n=0, pre_calls=0)
for line in open(agent / 'runs.jsonl'):
    run = json.loads(line)
    tid = run.get('id') or run.get('instance_id')
    calls = []
    for step in map(json.loads, open(agent / 'llm_calls' / f'{tid}.jsonl')):
        for c in step.get('tool_calls') or []:
            if c['name'] not in FREE:
                try:
                    args = json.loads(c.get('arguments') or '{}')
                except json.JSONDecodeError:
                    args = {}
                calls.append((c['name'], args))
    first_edit, pytest_runs, pre, post, scratch = None, 0, 0, 0, 0
    for i, (name, args) in enumerate(calls, 1):
        cmd = str(args.get('command', '')) if name == 'run_command' else ''
        path = str(args.get('filepath') or args.get('path') or args.get('file_path') or '')
        if name in ('edit_file', 'write_file') and SCRATCH_FILE.search(path):
            scratch += 1
            continue
        inline = bool(cmd and (INLINE.search(cmd) or SCRATCH_RUN.search(cmd)))
        writes = bool(cmd and WRITES.search(cmd) and '/tmp/' not in cmd)
        edits = (name in ('edit_file', 'write_file') and not path.startswith('/tmp')) or (inline and writes)
        if cmd and PYTEST.search(cmd):
            pytest_runs += 1
        elif inline and not writes:
            if first_edit is None:
                pre += 1
            else:
                post += 1
        if edits and first_edit is None:
            first_edit = i
    br = b.get(tid, {})
    stop = run.get('agent_error') or ('submitted' if run.get('patch') else 'no patch')
    print(f"| {tid} | {run.get('resolved')} | {br.get('resolved', '-')} | {pytest_runs} | {br.get('test_runs', '-')} | {pre} | {post} | "
          f"{first_edit} | {scratch} | {len(calls)} | {str(stop)[:40]} |")
    totals['n'] += 1
    totals['solved'] += bool(run.get('resolved'))
    totals['b_solved'] += br.get('resolved') == 'True'
    totals['pytest_tasks'] += pytest_runs > 0
    totals['pre'] += pre > 0
    totals['post'] += post > 0
    totals['pre_calls'] += pre
print()
print(f"P1 solved {totals['solved']} of {totals['n']} (B {totals['b_solved']}); ran pytest in {totals['pytest_tasks']} tasks; "
      f"a check before the edit in {totals['pre']} tasks ({totals['pre_calls']} calls), after it in {totals['post']}")
