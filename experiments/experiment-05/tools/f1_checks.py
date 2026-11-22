"""Read F1's mechanism checks, time check and solves from a downloaded run (report.md, 3.7).

    python3 -I tools/f1_checks.py AGENT_DIR [TASK_LIST]

AGENT_DIR is results/<run>/agent from `kaggle kernels output`. With TASK_LIST, only those tasks are counted,
so F1's 20-task run can be read on the 19 tasks it shares with P2's run. Run it on both runs and compare.
F2 adds: refused writes to /tmp, heredoc probes, probes before the first edit, and edits whose own
call or next call runs pytest. get_status and submit_patch are free calls and are left out of every count, as in experiment 04.
"""

from __future__ import annotations

import glob
import json
import os
import re
import statistics as st
import sys

FREE = {'get_status', 'submit_patch'}
TOOLS = {'run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch',
         'get_code_neighbors', 'search_similar_code', 'get_code_subgraph'}
CALL_CAP, TIME_CAP_S = 28, 480


def observation(step: dict) -> str:
    o = step.get('observation')
    return o.get('content', '') if isinstance(o, dict) else ''


def is_map(cmd: str) -> bool:
    return '## files by hits' in cmd and '## tests' in cmd


def is_edit(name: str, cmd: str, out: str = '') -> bool:
    """A successful edit: edit_file or write_file that returned ok (refused /tmp writes don't count), or the heredoc edit."""
    return (name in ('edit_file', 'write_file') and '"status": "ok"' in out) or 'EDIT APPLIED' in cmd


def main() -> int:
    d = sys.argv[1]
    keep = set(open(sys.argv[2]).read().split()) if len(sys.argv) > 2 else None
    runs = {}
    for line in open(os.path.join(d, 'runs.jsonl')):
        r = json.loads(line)
        if keep is None or r['id'] in keep:
            runs[r['id']] = r
    c = dict(tasks=len(runs), solved=0, map_first=0, map_tests_nonempty=0, looked_at_tests=0,
             tests_after_edit=0, edits=0, edits_chained=0, grep_then_read=0, python_c=0,
             root_scratch_patches=0, text_tool_calls=0, unknown_tool_calls=0, model_calls=0,
             call_cap_stops=0, time_cap_stops=0, tmp_write_refused=0, heredoc_probes=0,
             edits_checked_next=0, check_cmd_runs=0, check_passed=0,
             submit_after_pass=0, nearest_shown=0,
             check_on_nearest=0)
    first_edits, agent_s, cap_tasks, unknown, probes_before = [], [], [], set(), []
    for tid, r in sorted(runs.items()):
        c['solved'] += bool(r['resolved'])
        steps = json.load(open(os.path.join(d, 'traces', f'trace_{tid}.json')))['steps']
        calls = []
        for s in steps:
            for tc in s.get('tool_calls') or []:
                if tc['function_name'] not in TOOLS:
                    unknown.add(tc['function_name'])
                if tc['function_name'] in FREE:
                    continue
                a = tc.get('arguments') or {}
                calls.append((tc['function_name'], a, a.get('command', '') if isinstance(a, dict) else '', observation(s)))
        if calls and calls[0][0] == 'run_command' and is_map(calls[0][2]):
            c['map_first'] += 1
            out = calls[0][3]
            tail = out.split('## tests', 1)[1] if '## tests' in out else ''
            c['map_tests_nonempty'] += bool(re.search(r'test\S*\.py:\d+:', tail))
        looked = any(
            (n == 'read_file' and re.search(r'(^|/)tests?/|test_', str(a.get('filepath', ''))))
            or (n == 'run_command' and re.search(r'(^|/)tests?/|test_\w*\.py', cmd) and not re.search(r'\bpytest\b', cmd))
            for n, a, cmd, _ in calls)
        c['looked_at_tests'] += looked
        fe = next((i + 1 for i, (n, a, cmd, o) in enumerate(calls) if is_edit(n, cmd, o)), None)
        if fe:
            first_edits.append(fe)
            c['tests_after_edit'] += any(re.search(r'\bpytest\b', cmd) for _, _, cmd, _ in calls[fe - 1:])
        probe = lambda n, cmd, o: n == 'run_command' and bool(re.search(r'python3? (-c|- <<)', cmd)) and not is_edit(n, cmd, o)
        probes_before.append(sum(probe(n, cmd, o) for n, a, cmd, o in calls[:(fe or len(calls) + 1) - 1]))
        # F4: runs of the check command, how many passed, and how many passes were followed by submit_patch.
        all_names = [tc['function_name'] for s in steps for tc in (s.get('tool_calls') or [])]
        for s_i, s in enumerate(steps):
            for tc in s.get('tool_calls') or []:
                cmd = (tc.get('arguments') or {}).get('command', '') if tc['function_name'] == 'run_command' else ''
                if 'CHECK_EXIT=' in cmd:
                    c['check_cmd_runs'] += 1
                    if 'Check passed.' in observation(s):
                        c['check_passed'] += 1
                        later = [t['function_name'] for s2 in steps[s_i + 1:s_i + 3] for t in (s2.get('tool_calls') or [])]
                        c['submit_after_pass'] += 'submit_patch' in later[:2]
        # F4: the map's nearest test file, and whether a later pytest run used it.
        if calls and is_map(calls[0][2]):
            m = re.search(r'## nearest test\\n(\S+\.py) line', calls[0][3])
            if m:
                c['nearest_shown'] += 1
                f = m.group(1).lstrip('./')
                c['check_on_nearest'] += any('pytest' in cmd and f in cmd for _, _, cmd, _ in calls[1:])
        for i, (n, a, cmd, o) in enumerate(calls):
            if n == 'write_file' and 'Path traversal' in o:
                c['tmp_write_refused'] += 1
            if probe(n, cmd, o) and '- <<' in cmd:
                c['heredoc_probes'] += 1
            if is_edit(n, cmd, o):
                nxt = calls[i + 1][2] if i + 1 < len(calls) else ''
                c['edits_checked_next'] += bool(re.search(r'\bpytest\b', cmd + nxt))
                c['edits'] += 1
                c['edits_chained'] += ('EDIT APPLIED' in cmd and bool(re.search(r'\bpytest\b', cmd)))
            if n == 'run_command' and re.search(r'python3? -c', cmd) and not is_edit(n, cmd, o):   # probes, not edits
                c['python_c'] += 1
            if i + 1 < len(calls) and n == 'run_command' and re.match(r'\s*grep', cmd) and calls[i + 1][0] == 'read_file':
                c['grep_then_read'] += 1
        files = re.findall(r'^diff --git a/(\S+)', r.get('patch') or '', re.M)
        c['root_scratch_patches'] += any('/' not in f and f.endswith('.py') for f in files)
        n_calls = r.get('tool_calls_used') or r.get('tool_calls') or len(calls)
        if n_calls >= CALL_CAP:
            c['call_cap_stops'] += 1
            cap_tasks.append(f"{tid}{'' if r['resolved'] else ' (lost)'}")
        secs = r.get('agent_seconds')
        if secs is not None:
            agent_s.append(secs)
            c['time_cap_stops'] += secs >= TIME_CAP_S - 5 or 'timeout' in str(r.get('agent_error') or '').lower()
        lc = os.path.join(d, 'llm_calls', f'{tid}.jsonl')
        if os.path.exists(lc):
            for line in open(lc):
                m = json.loads(line)
                c['model_calls'] += 1
                if not (m.get('tool_calls') or []) and '<|tool_call>' in (m.get('content') or ''):
                    c['text_tool_calls'] += 1
                c['unknown_tool_calls'] += sum(t['name'] not in TOOLS for t in m.get('tool_calls') or [])
    for k, v in c.items():
        print(f'{k:22} {v}')
    print(f"{'median_first_edit':22} {st.median(first_edits) if first_edits else None}")
    print(f"{'median_probes_before_first_edit':22} {st.median(probes_before) if probes_before else None}")
    print(f"{'mean_agent_seconds':22} {round(st.mean(agent_s), 1) if agent_s else None}")
    print(f"{'call_cap_tasks':22} {', '.join(cap_tasks) or 'none'}")
    print(f"{'unknown_tool_names':22} {sorted(unknown) or 'none'}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
