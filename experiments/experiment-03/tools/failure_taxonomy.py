"""Why did each unsolved task fail? A repo-agnostic classification of runs that kept their patches.

    python3 -I tools/failure_taxonomy.py OUT_CSV LABEL=RUNS_JSONL:TASKS_JSONL:MAX_CALLS [...]

For every unsolved task in each run:
- where: no patch / wrong files (none of the files the reference fix changes) / some of them / all of them.
  Test files are left out on both sides, as the grader drops the agent's test changes;
- failure: how the graded tests failed, from the grader's output. interface = a name, attribute, import
  or signature the tests use is missing or different; broken = syntax or indentation error; behaviour =
  assertions fail; timeout; other;
- stop: what ended the run. call cap (all counted calls used), time cap (session timeout), submitted.
Prints one table per run and a pooled table, and writes every classified task to OUT_CSV.
"""
import csv
import json
import re
import sys
from collections import Counter

TEST_PATH = re.compile(r'(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$')


def files_of(patch: str) -> set[str]:
    files = set()
    for line in (patch or '').splitlines():
        if line.startswith('+++ ') or line.startswith('--- '):
            path = line[4:].split('\t')[0].strip()
            if path != '/dev/null':
                path = path[2:] if path[:2] in ('a/', 'b/') else path
                if not TEST_PATH.search(path):
                    files.add(path)
    return files


def failure_kind(output: str) -> str:
    out = output or ''
    if re.search(r'Timeout|timed out|TimeoutExpired', out) and not re.search(r'\d+ passed', out):
        return 'timeout'
    if re.search(r'SyntaxError|IndentationError', out):
        return 'broken'
    if re.search(r"ImportError|ModuleNotFoundError|cannot import name|AttributeError|NameError|"
                 r"unexpected keyword argument|missing \d+ required|takes \d+ positional|got an unexpected", out):
        return 'interface'
    if re.search(r'AssertionError|\bassert\b|Failed: DID NOT RAISE|DID NOT WARN', out):
        return 'behaviour'
    return 'other'


def summary_counts(output: str) -> tuple[int, int]:
    tail = (output or '')[-3000:]
    failed = sum(int(n) for n in re.findall(r'(\d+) (?:failed|error)', tail))
    passed = sum(int(n) for n in re.findall(r'(\d+) passed', tail))
    return failed, passed


def classify(run: dict, task: dict, max_calls: int) -> dict:
    patch = run.get('patch') or ''
    gold, mine = files_of(task['patch']), files_of(patch)
    if not patch.strip():
        where = 'no patch'
    elif not mine & gold:
        where = 'wrong files'
    elif gold - mine:
        where = 'some files'
    else:
        where = 'all files'
    err = str(run.get('agent_error') or '')
    calls = run.get('tool_calls_used') or run.get('tool_calls') or 0
    stop = 'time cap' if 'timeout' in err.lower() else 'call cap' if calls >= max_calls else 'submitted'
    output = (run.get('result') or {}).get('test_output') or ''
    failed, passed = summary_counts(output)
    return dict(task=run['id'], where=where, failure=failure_kind(output) if patch.strip() else 'no patch',
                stop=stop, calls=calls, gold_files=len(gold), patch_files=len(mine), extra_files=len(mine - gold),
                tests_failed=failed, tests_passed=passed)


def table(title: str, rows: list[dict], n_runs: int) -> None:
    print(f'\n### {title}: {len(rows)} unsolved of {n_runs}')
    for field in ('where', 'failure', 'stop'):
        counts = Counter(r[field] for r in rows)
        print(f'- {field}: ' + ', '.join(f'{k} {v}' for k, v in counts.most_common()))
    cross = Counter((r['where'], r['failure']) for r in rows if r['where'] in ('all files', 'some files'))
    if cross:
        print('- right place, by failure: ' + ', '.join(f'{w} / {f} {n}' for (w, f), n in cross.most_common()))


def main() -> int:
    out_csv, specs = sys.argv[1], sys.argv[2:]
    pooled, total, rows_out = [], 0, []
    for spec in specs:
        label, rest = spec.split('=', 1)
        runs_path, tasks_path, max_calls = rest.rsplit(':', 2)
        tasks = {t['instance_id']: t for t in map(json.loads, open(tasks_path)) if t}
        runs = [json.loads(l) for l in open(runs_path) if l.strip()]
        rows = [dict(run=label, **classify(r, tasks[r['id']], int(max_calls))) for r in runs if not r['resolved']]
        table(f'{label} ({sum(r["resolved"] for r in runs)} solved)', rows, len(runs))
        pooled += rows
        total += len(runs)
        rows_out += rows
    table('All runs pooled', pooled, total)
    with open(out_csv, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
