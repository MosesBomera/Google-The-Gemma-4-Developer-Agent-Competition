"""Parser go/no-go for arm D (experiment 02 plan, task 2.1).

vLLM 0.19.1's gemma4 tool parser can loop forever on a malformed array (753973), which
hangs the server for the rest of the run. Arm D gives one agent, the installer, the
run_skill_script tool, whose schema has array and object arguments. This script feeds
the parser the calls that installer could plausibly write, plus the coder's new
run_command calls, each in a child process with a time limit.

Go: no plausible call hangs, and the control case (a known hang) does hang, which
shows the detector works. Prints one line per case and a verdict, and writes
parser-gonogo.json next to this file.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

D = '<|"|>'
TOOLKIT = '/workspace/.git/g4t'

# (name, raw argument text as it appears between the braces, expected outcome)
CASES = [
    # The installer's intended call and the variations a model might add.
    ('installer: intended call', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D}', 'ok'),
    ('installer: path without scripts/', f'skill_name:{D}toolkit{D},file_path:{D}install.py{D}', 'ok'),
    ('installer: empty args list', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},args:[]', 'ok'),
    ('installer: empty args object', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},args:{{}}', 'ok'),
    ('installer: args list of strings', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},args:[{D}--force{D}]', 'ok'),
    ('installer: args list, bare words', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},args:[--force, -v]', 'ok'),
    ('installer: args object with values', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},args:{{target:{D}/workspace{D}}}', 'ok'),
    ('installer: empty positional_args', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},positional_args:[]', 'ok'),
    ('installer: empty short_options', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},short_options:{{}}', 'ok'),
    ('installer: nested empty list', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},args:[[]]', 'ok'),
    ('installer: backtick-closed string', f'skill_name:{D}toolkit`,file_path:{D}scripts/install.py{D}', 'ok'),
    ('installer: unterminated string', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py', 'ok'),
    ('installer: list with unterminated string', f'skill_name:{D}toolkit{D},file_path:{D}scripts/install.py{D},args:[{D}--force]', 'ok'),
    ('installer: load_skill call', f'skill_name:{D}toolkit{D}', 'ok'),
    ('installer: list_skills call', '', 'ok'),
    # The coder's new run_command calls.
    ('coder: check.py', f'command:{D}python3 {TOOLKIT}/check.py{D}', 'ok'),
    ('coder: outline.py with symbol', f'command:{D}python3 {TOOLKIT}/outline.py fastapi/routing.py APIRoute.__init__{D}', 'ok'),
    ('coder: command as list of strings', f'command:[{D}python3{D},{D}{TOOLKIT}/check.py{D}]', 'ok'),
    ('coder: path with brackets in a string', f'command:{D}python3 {TOOLKIT}/outline.py a.py x[0]{D}', 'ok'),
    # Control: the known hang (a bare list element that starts with "]").
    ('control: known hang', f'command:[{D}grep{D}, x[0]]', 'hang'),
]


def _parse(args_text: str, out: mp.Queue) -> None:
    from gemma4_args import _parse_gemma4_args
    try:
        out.put(('ok', json.dumps(_parse_gemma4_args(args_text), ensure_ascii=False)))
    except Exception as exc:  # the server catches parser exceptions; they don't hang it
        out.put(('error', repr(exc)))


def run_case(args_text: str, seconds: float = 5.0) -> tuple[str, str]:
    q: mp.Queue = mp.Queue()
    p = mp.Process(target=_parse, args=(args_text, q))
    p.start()
    p.join(seconds)
    if p.is_alive():
        p.kill()
        p.join()
        return 'hang', f'no result after {seconds:.0f} s'
    return q.get() if not q.empty() else ('error', f'exit code {p.exitcode}')


def main() -> int:
    rows, bad = [], []
    for name, text, expected in CASES:
        outcome, detail = run_case(text)
        observed = 'hang' if outcome == 'hang' else 'ok'
        good = observed == expected
        rows.append({'case': name, 'expected': expected, 'observed': outcome, 'detail': detail[:200], 'pass': good})
        print(f"{'PASS' if good else 'FAIL'}  {name}: {outcome}  {detail[:110]}")
        if not good:
            bad.append(name)
    verdict = 'GO' if not bad else 'NO-GO'
    print(f'\nParser go/no-go: {verdict}' + (f' (failed: {", ".join(bad)})' if bad else ''))
    (HERE / 'parser-gonogo.json').write_text(json.dumps({'verdict': verdict, 'cases': rows}, indent=1) + '\n')
    return 0 if verdict == 'GO' else 1


if __name__ == '__main__':
    sys.exit(main())
