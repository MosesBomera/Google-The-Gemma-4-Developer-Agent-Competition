"""Disguise every task in a task list and write what the run notebook's disguised mode reads.

    python3 -I tools/disguise_all.py TASK_LIST SNAPSHOTS_DIR TASKS_JSONL OUT_DIR DISGUISED_LIST [--mess]

Runs disguise.py on each original ID in TASK_LIST (snapshots from SNAPSHOTS_DIR/<id>.tgz), then
writes OUT_DIR/disguised-tasks.jsonl (every disguised task, in list order) and DISGUISED_LIST
(the disguised IDs, one per line). OUT_DIR/snapshots, tasks and reports come from disguise.py.
A task whose snapshot already exists in OUT_DIR is not redone.
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from disguise import ALIASES  # noqa: E402


def main() -> int:
    task_list, snapshots, tasks_jsonl, out, disguised_list = map(Path, sys.argv[1:6])
    repos = {t['instance_id']: t['repo'] for t in map(json.loads, tasks_jsonl.open())}
    new_ids = []
    for orig_id in task_list.read_text().split():
        new_id = f"{ALIASES[repos[orig_id]][1]}_{orig_id.split('_')[-1]}"
        if not (out / 'snapshots' / f'{new_id}.tgz').exists():
            subprocess.run([sys.executable, '-I', str(Path(__file__).with_name('disguise.py')),
                            str(snapshots / f'{orig_id}.tgz'), str(tasks_jsonl), orig_id, str(out), *sys.argv[6:]],
                           check=True)
        new_ids.append(new_id)
    with (out / 'disguised-tasks.jsonl').open('w') as f:
        for new_id in new_ids:
            f.write((out / 'tasks' / f'{new_id}.json').read_text().strip() + '\n')
    disguised_list.write_text('\n'.join(new_ids) + '\n')
    leftovers = {i: json.loads((out / 'reports' / f'{i}.json').read_text()).get('leftover_lines') for i in new_ids}
    print(f'{len(new_ids)} tasks; leftover lines per task: {leftovers}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
