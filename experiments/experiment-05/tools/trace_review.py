"""Per-task waste counts and map source-section pollution for one swing run (report section 3E).

    python3 tools/trace_review.py AGENT_DIR

AGENT_DIR is results/<run>/agent. get_status and submit_patch are free and left out of every count.
"First source edit" counts only a successful edit_file or heredoc edit (EDIT APPLIED); f1_checks.py's
first edit also counts write_file, so a scratch repro.py written early counts there as an edit.
"""

from __future__ import annotations

import collections
import json
import os
import re
import statistics as st
import sys

FREE = {'submit_patch', 'get_status'}
JUNK = re.compile(r'^(\./)?(benchmarks|examples|docs|docs_src|scripts)/')


def obs(step: dict) -> str:
    return json.dumps((step.get('observation') or {}).get('content', ''))


def main() -> int:
    d = sys.argv[1]
    runs = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(d, 'runs.jsonl'))}
    tot = collections.Counter()
    firsts = []
    print('task solved calls first_src_edit write_file full_reads grep_fail dup_reads map_source map_junk')
    for tid in sorted(runs):
        steps = json.load(open(os.path.join(d, 'traces', f'trace_{tid}.json')))['steps']
        n, first, seen, c = 0, None, set(), collections.Counter()
        src_lines = junk = 0
        for s in steps:
            for tc in s.get('tool_calls') or []:
                fn, a, o = tc['function_name'], tc.get('arguments') or {}, obs(s)
                if fn in FREE:
                    continue
                n += 1
                cmd = a.get('command', '') if fn == 'run_command' else ''
                if first is None and ((fn == 'edit_file' and '\\"status\\": \\"ok' in o) or 'EDIT APPLIED' in cmd):
                    first = n
                if fn == 'write_file':
                    c['write'] += 1
                if fn == 'read_file':
                    c['full'] += 'start_line' not in a
                    key = (a.get('filepath'), a.get('start_line'), a.get('end_line'))
                    c['dup'] += key in seen
                    seen.add(key)
                if 'grep' in cmd and 'exit_code\\": 1' in o and '## files by hits' not in cmd:
                    c['grepfail'] += 1
                if n == 1 and '## files by hits' in cmd:
                    out = json.loads(s['observation']['content']).get('stdout', '')
                    if '## source' in out:
                        sec = out.split('## source')[1].split('## tests')[0].strip().splitlines()
                        src_lines, junk = len(sec), sum(bool(JUNK.match(l)) for l in sec)
        if first:
            firsts.append(first)
        tot.update(c)
        print(tid, int(runs[tid]['resolved']), n, first, c['write'], c['full'], c['grepfail'], c['dup'], src_lines, junk)
    print('totals', dict(tot))
    print('median first source edit', st.median(firsts) if firsts else None, f'({len(firsts)} tasks with one)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
