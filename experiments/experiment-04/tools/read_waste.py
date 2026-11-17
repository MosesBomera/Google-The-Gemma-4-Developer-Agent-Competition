"""Count the read_file calls in a downloaded run that give the agent nothing new (report.md, section 2.5).

    python3 tools/read_waste.py RESULTS_DIR [RESULTS_DIR ...]     (each holds agent/traces and agent/compactions)

For each run it prints:
- tool calls by tool;
- reads without a clean range: read_file calls whose arguments aren't exactly filepath, start_line and
  end_line. Most give only the file path and get lines 1 to 150; some carry a corrupted argument name
  such as start_line with a trailing quote, which the tool ignores;
- repeat reads: reads where at least 80% of the requested lines were already shown in that task, split
  into before and after the task's first compaction;
- the same repeat counts for the tasks that stopped at the call cap.
A read with no usable end line is counted as lines start to start + 150, what the tool returns.

Reads through run_command (R1, section 2.5) count too: each `sed -n 'A,Bp' FILE` or `cat -n FILE | sed -n 'A,Bp'`
range in a command is one range read, numbered when the file goes through cat -n or nl first. A command
holding two ranges counts as one read call with two ranges. These are reported separately, with the share
of range reads that were numbered.
"""

from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

CLEAN = {'filepath', 'start_line', 'end_line'}
# cat -n FILE | sed -n 'A,Bp'   or   nl -ba FILE | sed -n 'A,Bp'   (numbered)
NUMBERED = re.compile(r"(?:cat\s+-n|nl(?:\s+-\w+)*)\s+(\S+)\s*\|\s*sed\s+-n\s+['\"]?(\d+),(\d+)p")
# sed -n 'A,Bp' FILE   (plain)
PLAIN = re.compile(r"sed\s+-n\s+['\"]?(\d+),(\d+)p['\"]?\s+(\S+)")


def command_ranges(command: str) -> list[tuple[str, int, int, bool]]:
    """The file ranges a run_command prints: (file, start, end, numbered)."""
    out = [(m.group(1), int(m.group(2)), int(m.group(3)), True) for m in NUMBERED.finditer(command)]
    out += [(m.group(3), int(m.group(1)), int(m.group(2)), False) for m in PLAIN.finditer(command)
            if not m.group(3).startswith('|')]
    return out


def as_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def task_stats(trace: Path, compactions: Path, cap: int) -> dict:
    first_c = float('inf')
    if compactions.exists():
        first_c = min((json.loads(line)['t'] for line in compactions.open() if line.strip()), default=first_c)
    calls = collections.Counter()
    seen: dict[str, set[int]] = {}
    st = collections.Counter()
    for step in json.loads(trace.read_text())['steps']:
        for tc in step.get('tool_calls') or []:
            name, args = tc['function_name'], tc.get('arguments') or {}
            calls[name] += 1
            if name == 'run_command':
                ranges = command_ranges(args.get('command') or '')
                if ranges:
                    st['cmd_reads'] += 1
                    phase = 'after' if (tc.get('extra') or {}).get('timestamp', 0) > first_c else 'before'
                    st[f'reads_{phase}'] += 1
                    repeat = True
                    for path, start, end, numbered in ranges:
                        st['cmd_ranges'] += 1
                        st['cmd_numbered'] += numbered
                        if end < start:
                            end = start
                        lines = set(range(start, end + 1))
                        old = seen.setdefault(path, set())
                        repeat &= len(lines & old) >= 0.8 * len(lines)
                        old |= lines
                    st['cmd_multi'] += len(ranges) > 1
                    if repeat:
                        st[f'repeat_{phase}'] += 1
                continue
            if name != 'read_file':
                continue
            st['reads'] += 1
            if set(args) != CLEAN:
                st['unclean'] += 1
            if any(k.rstrip('"') != k for k in args):
                st['corrupted_name'] += 1
            start = as_int(args.get('start_line'), 1)
            end = as_int(args.get('end_line'), 0)
            if end < start:
                end = start + 150
            lines = set(range(start, end + 1))
            old = seen.setdefault(args.get('filepath') or args.get('filepath"') or '', set())
            phase = 'after' if (tc.get('extra') or {}).get('timestamp', 0) > first_c else 'before'
            st[f'reads_{phase}'] += 1
            if len(lines & old) >= 0.8 * len(lines):
                st[f'repeat_{phase}'] += 1
            old |= lines
    counted = sum(n for name, n in calls.items() if name not in ('get_status', 'submit_patch'))
    st['at_cap'] = int(counted >= cap)
    return {'calls': calls, 'stats': st}


def main() -> int:
    for arg in sys.argv[1:]:
        root = Path(arg)
        agent = root / 'agent' if (root / 'agent').is_dir() else root
        meta = json.loads((root / 'meta.json').read_text()) if (root / 'meta.json').exists() else {}
        cap = as_int(str(meta).split("'max_tool_calls': ")[-1].split(',')[0], 28) if meta else 28
        calls = collections.Counter()
        tot = collections.Counter()
        capped = collections.Counter()
        n_tasks = n_comp = 0
        for trace in sorted((agent / 'traces').glob('trace_*.json')):
            task = trace.stem[len('trace_'):]
            n_tasks += 1
            comp = agent / 'compactions' / f'{task}.jsonl'
            if comp.exists():
                n_comp += sum(1 for line in comp.open() if line.strip())
            r = task_stats(trace, agent / 'compactions' / f'{task}.jsonl', cap)
            calls.update(r['calls'])
            tot.update(r['stats'])
            if r['stats']['at_cap']:
                capped.update(r['stats'])
                capped['tasks'] += 1
        print(f'== {root}')
        print(f'  tool calls: {dict(calls)}')
        print(f"  reads {tot['reads']}, without a clean range {tot['unclean']}, "
              f"with a corrupted argument name {tot['corrupted_name']}")
        print(f"  run_command reads {tot['cmd_reads']} ({tot['cmd_ranges']} ranges, {tot['cmd_numbered']} numbered, "
              f"{tot['cmd_multi']} with two or more ranges); all reads per task "
              f"{(tot['reads'] + tot['cmd_reads']) / max(1, n_tasks):.1f}; compactions per task {n_comp / max(1, n_tasks):.2f}")
        print(f"  repeat reads (read_file and run_command): before the first compaction {tot['repeat_before']} of {tot['reads_before']}, "
              f"after it {tot['repeat_after']} of {tot['reads_after']}")
        print(f"  tasks at the call cap ({cap}): {capped['tasks']}, repeat reads in them "
              f"{capped['repeat_before']} before and {capped['repeat_after']} after the first compaction, "
              f"of {capped['reads'] + capped['cmd_reads']} reads")
    return 0


if __name__ == '__main__':
    sys.exit(main())
