"""Summarize one downloaded experiment 04 run and save its records under runs/NAME/.

    python3 tools/summarize_run.py OUTPUT_DIR NAME     (run from experiments/experiment-04/)

OUTPUT_DIR is what `kaggle kernels output` downloaded: the kernel log plus results/<run>/. The script
writes runs/NAME/outcomes.csv (one row per task) and runs/NAME/meta.json (the run's own meta.json with
a summary block added), and prints the numbers report.md section 3.3 reads:
- solves, patches, mean agent time, stops at the call cap and the time cap (both read from the run's own
  submission/eval_config.yaml);
- the kernel's wall time, which is what the GPU quota counts, and vLLM start-up;
- model time per call, and calls that ran to the output limit (runaways);
- L8 and C8S: in how many tasks /tmp/names.txt was written before the first edit;
- C8G and C8S: the share of thinking steps that start with a state line.

The session timeout counts as a stop at the time cap, not as an agent error.

An edit is an edit_file or write_file call, or a run_command whose text holds EDIT APPLIED, the marker
every bundle's heredoc edit prints.
"""

from __future__ import annotations

import csv
import json
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def agent_error(run: dict) -> str:
    """The run's error message, leaving out the 8-minute session timeout, which is the time cap."""
    msg = (run.get('result') or {}).get('error_message') or ''
    return '' if 'exceeded session timeout' in msg else msg


def main() -> int:
    out_dir, name = Path(sys.argv[1]), sys.argv[2]
    (res,) = [p for p in (out_dir / 'results').iterdir() if p.is_dir()]
    meta = json.loads((res / 'meta.json').read_text())
    runs = [json.loads(line) for line in (res / 'agent' / 'runs.jsonl').read_text().splitlines()]
    log = json.loads(next(out_dir.glob('*.log')).read_text())
    cfg = (out_dir / 'submission' / 'eval_config.yaml').read_text()
    call_cap = int(re.search(r'max_tool_calls:\s*(\d+)', cfg).group(1))
    time_cap_s = 60 * int(re.search(r'max_time_minutes:\s*(\d+)', cfg).group(1))
    times = [e['time'] for e in log if 'time' in e]
    wall = times[-1] if times else None

    rows, call_s, runaways, names_first, state_lines, steps = [], [], 0, 0, 0, 0
    for r in runs:
        tid = r['id']
        calls_path = res / 'agent' / 'llm_calls' / f'{tid}.jsonl'
        calls = [json.loads(x) for x in calls_path.read_text().splitlines()] if calls_path.exists() else []
        first_names = first_edit = None
        n_tool = 0
        for c in calls:
            if c.get('ok') and c.get('seconds') is not None:
                call_s.append(c['seconds'])
            if c.get('finish_reason') == 'length' or (c.get('max_tokens') and c.get('completion_tokens') and c['completion_tokens'] >= c['max_tokens']):
                runaways += 1
            reasoning = (c.get('reasoning') or '').lstrip()
            if reasoning:
                steps += 1
                state_lines += bool(re.match(r'\W*state\b', reasoning, flags=re.I))
            for t in c.get('tool_calls') or []:
                n_tool += 1
                args = t.get('arguments') or ''
                if first_names is None and t['name'] == 'run_command' and '/tmp/names.txt' in args and first_edit is None:
                    first_names = n_tool
                if first_edit is None and (t['name'] in ('edit_file', 'write_file') or (t['name'] == 'run_command' and 'EDIT APPLIED' in args)):
                    first_edit = n_tool
        names_first += first_names is not None and (first_edit is None or first_names < first_edit)
        stop = 'call_cap' if r['tool_calls'] >= call_cap else 'time_cap' if r['duration_seconds'] >= time_cap_s - 1 else 'ended'
        rows.append({'task': tid, 'resolved': r['resolved'], 'tool_calls': r['tool_calls'],
                     'agent_seconds': round(r['duration_seconds'], 1), 'patch_chars': len(r.get('patch') or ''),
                     'stop': stop, 'first_edit_call': first_edit or '', 'names_file_call': first_names or '',
                     'agent_error': agent_error(r)})

    dest = HERE / 'runs' / name
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / 'outcomes.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    dur = [r['agent_seconds'] for r in rows]
    summary = {
        'call_cap': call_cap,
        'time_cap_seconds': time_cap_s,
        'kernel_wall_seconds': round(wall, 1) if wall else None,
        'vllm_startup_seconds': meta.get('timing', {}).get('vllm_startup_seconds'),
        'tasks': len(rows),
        'resolved': sum(r['resolved'] for r in rows),
        'patches': sum(r['patch_chars'] > 0 for r in rows),
        'agent_seconds_mean': round(st.mean(dur), 1),
        'call_cap_stops': sum(r['stop'] == 'call_cap' for r in rows),
        'time_cap_stops': sum(r['stop'] == 'time_cap' for r in rows),
        'agent_errors': sum(bool(r['agent_error']) for r in rows),
        'model_calls': len(call_s),
        'model_seconds_per_call': round(st.mean(call_s), 2) if call_s else None,
        'runaway_calls': runaways,
        'names_file_before_first_edit': names_first,
        'thinking_steps': steps,
        'state_line_steps': state_lines,
    }
    meta['summary'] = summary
    (dest / 'meta.json').write_text(json.dumps(meta, indent=1) + '\n')
    for k, v in summary.items():
        print(f'{k}: {v}')
    print(f'wrote runs/{name}/outcomes.csv and meta.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
