"""Sort failed, malformed and unparsed tool calls in a results folder by cause (plan task 2.4).

A results folder is what a run-<arm>.ipynb notebook writes: traces/trace_<id>.json (ATIF steps) and
llm_calls/<id>.jsonl. The classes follow the vLLM gemma4 parser mechanism reproduced offline
(way-forward report, section 11, item 3), plus two seen in the experiment 01 shakedown.

Classes, checked in this order:
  array-for-string         a list or object where every built-in tool wants a string or int;
                           the server hang risk (753973), counted even when the call succeeded
  bad-string-close         a string closed with a backtick, so the parser ran into the next
                           argument: a value ending in `,name: or a value turned into a key,
                           or a leaked <|"|> token (756051)
  quote-in-key             an argument name with a stray quote or backtick around a real
                           parameter name ("start_line\""); the tool ignores it silently
  plain-quoted             a value that starts with a plain JSON quote, which the parser keeps
                           and cuts at the first comma
  unknown-arg              an argument name the tool doesn't have
  applied-then-bash-error  a heredoc printed EDIT APPLIED, then the command failed
  outside-workspace        a file tool given a path outside /workspace (e.g. /tmp), rejected
  unparsed                 no tool call recovered: the call text came back as plain content
  other                    any other rejected call, kept with its raw text

Not counted as call failures: commands that exit non-zero (CommandError) and calls refused
because a budget was spent (BudgetExceeded).

Usage: python3 classify_call_failures.py RESULTS_DIR [--jsonl OUT]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

TOOL_PARAMS = {
    "run_command": {"command"},
    "read_file": {"filepath", "start_line", "end_line"},
    "edit_file": {"filepath", "old_string", "new_string", "allow_multiple"},
    "write_file": {"filepath", "content"},
    "get_status": set(),
    "submit_patch": set(),
}
ALL_PARAMS = set().union(*TOOL_PARAMS.values())
FREE_TOOLS = {"get_status", "submit_patch"}
STRING_TOKEN = '<|"|>'
_CLOSE_INTO_NEXT = re.compile(r"`+\s*,\s*(" + "|".join(sorted(ALL_PARAMS)) + r")\s*:?\s*$")
_RAW_CALL = re.compile(r"<\|tool_call>|\bcall:?\s*(" + "|".join(TOOL_PARAMS) + r")\s*\{")
CLASSES = (
    "array-for-string", "bad-string-close", "quote-in-key", "plain-quoted", "unknown-arg",
    "applied-then-bash-error", "outside-workspace", "unparsed", "other",
)


def parse_observation(step: dict) -> dict:
    """The tool result as a dict; {} when absent, {'_text': ...} when not JSON."""
    raw = (step.get("observation") or {}).get("content", "")
    if isinstance(raw, dict):
        return raw
    try:
        value = json.loads(raw)
    except (TypeError, ValueError):
        return {"_text": str(raw)}
    return value if isinstance(value, dict) else {"_text": str(raw)}


def is_budget_refusal(obs: dict) -> bool:
    return obs.get("error_type") == "BudgetExceeded"


def is_rejected(obs: dict) -> bool:
    """A call the harness or framework refused, as opposed to a command that ran and failed."""
    if is_budget_refusal(obs):
        return False
    if "error" in obs and "status" not in obs:
        return True  # ADK framework error, e.g. missing mandatory parameters
    return obs.get("status") == "error" and obs.get("error_type") != "CommandError"


def classify_call(tool: str, args, obs: dict) -> str | None:
    """Return the failure class of one parsed call, or None if it is a sound call."""
    args = args if isinstance(args, dict) else {}
    params = TOOL_PARAMS.get(tool, ALL_PARAMS)
    keys = list(args)
    values = list(args.values())

    if any(isinstance(v, (list, dict)) for v in values):
        return "array-for-string"
    strings = [v for v in values if isinstance(v, str)]
    if (
        any(_CLOSE_INTO_NEXT.search(v) for v in strings)
        or any(STRING_TOKEN in s for s in [*strings, *keys])
        or any(k not in ALL_PARAMS and any(c in k for c in "\n `") for k in keys)
        or (tool in ("edit_file", "write_file") and _swallowed_next_param(tool, args))
    ):
        return "bad-string-close"
    if any(k not in params and k.strip("\"'` ") in params for k in keys):
        return "quote-in-key"
    if any(v.startswith('"') for v in strings):
        return "plain-quoted"
    if any(k not in params for k in keys):
        return "unknown-arg"
    stdout = str(obs.get("stdout", "")) + str(obs.get("_text", ""))
    if tool == "run_command" and "EDIT APPLIED" in stdout and (obs.get("exit_code") not in (0, None) or obs.get("status") == "error"):
        return "applied-then-bash-error"
    if is_rejected(obs):
        message = str(obs.get("error_message") or obs.get("error") or "")
        if "escapes workspace root" in message:
            return "outside-workspace"
        return "other"
    return None


def _swallowed_next_param(tool: str, args: dict) -> bool:
    """True when a mandatory parameter is missing and its name appears inside another value."""
    required = {"edit_file": ("filepath", "old_string", "new_string"), "write_file": ("filepath", "content")}[tool]
    missing = [p for p in required if p not in args]
    return any(f"{p}:" in v for p in missing for v in args.values() if isinstance(v, str))


def classify_results(results_dir: Path) -> list[dict]:
    """One row per failed, malformed or unparsed call across every task in a results folder."""
    rows = []
    for trace_path in sorted((results_dir / "traces").glob("trace_*.json")):
        task = trace_path.stem[len("trace_"):]
        counted = 0
        for step in json.loads(trace_path.read_text()).get("steps", []):
            for call in step.get("tool_calls") or []:
                tool, args = call.get("function_name"), call.get("arguments")
                obs = parse_observation(step)
                if tool not in FREE_TOOLS and not is_budget_refusal(obs):
                    counted += 1
                cls = classify_call(tool, args, obs)
                if cls:
                    rows.append({"task": task, "call": counted, "tool": tool, "class": cls,
                                 "raw": json.dumps(args)[:600],
                                 "result": str(obs.get("error_message") or obs.get("error") or "")[:300]})
        calls_path = results_dir / "llm_calls" / f"{task}.jsonl"
        if calls_path.exists():
            for line in calls_path.read_text().splitlines():
                row = json.loads(line)
                content = row.get("content") or ""
                if row.get("ok") and row.get("has_tools") and not row.get("tool_calls") and _RAW_CALL.search(content):
                    rows.append({"task": task, "call": None, "tool": None, "class": "unparsed",
                                 "raw": content[:600], "result": f"finish_reason={row.get('finish_reason')}"})
    return rows


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results_dir", type=Path)
    parser.add_argument("--jsonl", type=Path, help="write every classified call to this file")
    args = parser.parse_args(argv)
    rows = classify_results(args.results_dir)
    if args.jsonl:
        args.jsonl.write_text("".join(json.dumps(r) + "\n" for r in rows))
    counts = Counter(r["class"] for r in rows)
    print("| Class | Calls |\n| :--- | ---: |")
    for cls in CLASSES:
        print(f"| `{cls}` | {counts[cls]} |")
    print()
    print("| Task | Call | Tool | Class | Raw |\n| :--- | ---: | :--- | :--- | :--- |")
    for r in rows:
        raw = r["raw"][:90].replace("|", "\\|").replace("\n", "\\n")
        print(f"| {r['task']} | {r['call'] or ''} | {r['tool'] or ''} | `{r['class']}` | `{raw}` |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
