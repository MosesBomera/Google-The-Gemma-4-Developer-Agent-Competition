"""How fast does the coder reach the file the reference fix changes? A memory meter for our dev runs.

    python3 -I mem_meter.py TASKS_JSONL AGENT_DIR [SKIP_FIRST_CALL]

AGENT_DIR holds runs.jsonl and llm_calls/<task>.jsonl from one 30-task run. For each task:
- gold: the non-test source files the reference patch changes;
- issue_names_it: the issue text names a gold file by path, dotted module or file name;
- first_touch: the coder call (1-based) whose arguments first name a gold file;
- searched_first: whether a repository-wide search came before that call. A command that
  names one file (grep PATTERN rich/table.py) counts as going straight there, not searching.
SKIP_FIRST_CALL=1 drops the installer call (toolkit arms), so call 1 is the coder's first.
"""
import json
import re
import statistics
import sys
from pathlib import Path

tasks = {t['instance_id']: t for t in map(json.loads, open(sys.argv[1]))}
agent = Path(sys.argv[2])
skip = len(sys.argv) > 3 and sys.argv[3] == '1'
FREE = {'get_status', 'submit_patch'}
SEARCH = re.compile(r'\b(grep|rg|ag|find|git\s+grep|git\s+ls-files|ls|tree|git\s+log)\b')


def changed(patch):
    return re.findall(r'^\+\+\+ b/(\S+)', patch, flags=re.M)


def is_test(p):
    return bool(re.search(r'(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$|conftest\.py$', p))


def names(arg_text, path):
    stem = path[:-3] if path.endswith('.py') else path
    return path in arg_text or stem.replace('/', '.') in arg_text


rows = []
for line in open(agent / 'runs.jsonl'):
    run = json.loads(line)
    tid = run.get('instance_id') or run.get('task') or run.get('id')
    task = tasks[tid]
    gold = [p for p in changed(task['patch']) if p.endswith('.py') and not is_test(p)]
    if not gold:
        continue
    issue = task['problem_statement']
    issue_names = any(names(issue, g) or re.search(r'\b' + re.escape(Path(g).name) + r'\b', issue) for g in gold)
    calls = []
    for step in map(json.loads, open(agent / 'llm_calls' / f'{tid}.jsonl')):
        for c in step.get('tool_calls') or []:
            if c['name'] not in FREE:
                calls.append(c)
    if skip:
        calls = calls[1:]
    first, searched = None, False
    for i, c in enumerate(calls, 1):
        args = c.get('arguments') or ''
        if any(names(args, g) for g in gold):
            first = i
            break
        if c['name'] == 'run_command' and SEARCH.search(args):
            searched = True
    rows.append(dict(task=tid, resolved=bool(run.get('resolved')), issue_names_it=issue_names,
                     first_touch=first, searched_first=searched, calls=len(calls)))

touched = [r for r in rows if r['first_touch']]
print(f'{len(rows)} tasks with a source gold file; gold file named in a call in {len(touched)}')
print(f"first touch: median call {statistics.median(r['first_touch'] for r in touched)}, "
      f"at call 1 in {sum(r['first_touch'] == 1 for r in touched)}, by call 3 in {sum(r['first_touch'] <= 3 for r in touched)}")
for label, subset in (('issue names the gold file', [r for r in rows if r['issue_names_it']]),
                      ('issue does not name it', [r for r in rows if not r['issue_names_it']])):
    t = [r for r in subset if r['first_touch']]
    straight = [r for r in t if not r['searched_first']]
    print(f'{label}: {len(subset)} tasks; reached in {len(t)}; straight there, no search first: {len(straight)}; '
          f"median first touch {statistics.median([r['first_touch'] for r in t]) if t else '-'}; "
          f"resolved {sum(r['resolved'] for r in subset)}")
print()
for r in sorted(rows, key=lambda r: (r['issue_names_it'], r['first_touch'] or 99)):
    print(f"  {r['task']:<16} issue_names={str(r['issue_names_it']):<5} first_touch={str(r['first_touch']):<4} "
          f"searched_first={str(r['searched_first']):<5} resolved={r['resolved']}")
