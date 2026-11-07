"""Per-task metrics from a results folder (plan task 2.3, section 5), plus the headline numbers.

A results folder is what a run-<arm>.ipynb notebook writes for an agent run: runs.jsonl, traces/,
llm_calls/ and compactions/. Field sources are mapped in results.md, task 1.5.

Definitions (plan section 5):
  tool_calls         counted calls: get_status, submit_patch and calls refused after a
                     budget ran out don't count
  first_edit_call    counted-call index of the first call that changed a source file, by
                     edit_file, write_file, a heredoc that printed EDIT APPLIED, or another
                     run_command that writes (python -c ... write, sed -i, tee, >) and names a
                     source path: one inside a package directory, or one in the final patch
  source file        any file outside tests/, docs/ and docs_src/ that isn't a test module
                     and isn't a new file at the repository root (scratch scripts)
  malformed_calls    every class from classify_call_failures.py except outside-workspace
  stop_reason        time | calls | turns | context-error | nudge-limit | submitted | other;
                     the first budget that ran out (calls, when a call was refused)
  heredoc_*          heredocs fed to python (python3 - <<EOF), by printed result; a
                     cat <<EOF > file isn't one

Usage: python3 trace_metrics.py RESULTS_DIR [--csv OUT] [--cap-seconds 420]
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify_call_failures import FREE_TOOLS, classify_results, is_budget_refusal, parse_observation  # noqa: E402

COLUMNS = [
    "task", "repo", "resolved", "patch_nonempty", "agent_seconds", "stop_reason", "tool_calls",
    "first_edit_call", "malformed_calls", "edit_file_calls", "edit_file_failures",
    "heredoc_applied", "heredoc_already", "heredoc_not_found", "heredoc_none",
    "repeat_streak", "compactions", "max_prompt_tokens", "test_runs", "nudges",
]
_TEST_PATH = re.compile(r"(^|/)(tests?|docs|docs_src)/|(^|/)(test_[^/]*|[^/]*_test|conftest)\.py$")
_WRITES = re.compile(r"\.write\(|write_text\(|\bsed\s+-i|\btee\b|[^2&]>\s*[\w./]")
_PY_HEREDOC = re.compile(r"\bpython[\d.]*\s+(?:-\s+)?<<")
_PY_PATH = re.compile(r"(?<![\w/.])((?:/workspace/)?[\w.-]+(?:/[\w.-]+)*\.py)\b")


def changed_files(patch: str) -> list[str]:
    return sorted(set(re.findall(r"^\+\+\+ b/(.+)$", patch or "", flags=re.M)))


def new_files(patch: str) -> set[str]:
    return set(re.findall(r"^diff --git a/(\S+) b/\S+\nnew file mode", patch or "", flags=re.M))


def is_source(path: str, created: set[str] = frozenset()) -> bool:
    if _TEST_PATH.search(path):
        return False
    if "/" not in path and path in created:
        return False  # a scratch script left at the repository root
    return True


def _targets_source(tool: str, args: dict) -> bool:
    if tool in ("edit_file", "write_file"):
        path = str(args.get("filepath", "")).removeprefix("/workspace/")
        return not path.startswith("/") and is_source(path, {path} if tool == "write_file" and "/" not in path else set())
    return True


def _heredoc_result(command: str, stdout: str) -> str | None:
    """The printed result of a heredoc fed to python; None when the command isn't one."""
    if not _PY_HEREDOC.search(command):
        return None  # e.g. cat <<EOF > scratch.py, which writes a file rather than editing
    for label in ("EDIT APPLIED", "ALREADY APPLIED", "NOT FOUND"):
        if label in stdout:
            return label
    return "none"


def _writes_source(command: str, patched: set[str]) -> bool:
    """A shell command that writes, and names a source file in a package or in the final patch."""
    if not _WRITES.search(command):
        return False
    paths = {m.removeprefix("/workspace/") for m in _PY_PATH.findall(command)}
    return any(not p.startswith("/") and is_source(p) and ("/" in p or p in patched) for p in paths)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def task_metrics(results_dir: Path, run: dict, failures: list[dict]) -> dict:
    task = run["id"]
    trace_path = results_dir / "traces" / f"trace_{task}.json"
    steps = json.loads(trace_path.read_text()).get("steps", []) if trace_path.exists() else []
    llm_calls = read_jsonl(results_dir / "llm_calls" / f"{task}.jsonl")

    patched = set(changed_files(run.get("patch") or ""))
    counted = 0
    first_edit = None
    edit_calls = edit_failures = test_runs = 0
    heredoc = Counter()
    streak = best_streak = 0
    previous = None
    budget_refused = submitted = False
    for step in steps:
        for call in step.get("tool_calls") or []:
            tool, args = call.get("function_name"), call.get("arguments") or {}
            args = args if isinstance(args, dict) else {}
            obs = parse_observation(step)
            if is_budget_refusal(obs):
                budget_refused = True
                continue
            if tool == "submit_patch":
                submitted = True
            if tool in FREE_TOOLS:
                continue
            counted += 1
            key = (tool, json.dumps(args, sort_keys=True))
            streak = streak + 1 if key == previous else 1
            best_streak, previous = max(best_streak, streak), key

            ok = obs.get("status") == "ok" or (tool == "run_command" and obs.get("exit_code") == 0)
            command = str(args.get("command", "")) if tool == "run_command" else ""
            stdout = str(obs.get("stdout", ""))
            if tool == "edit_file":
                edit_calls += 1
                edit_failures += not ok
            if "pytest" in command:
                test_runs += 1
            result = _heredoc_result(command, stdout) if command else None
            if result:
                heredoc[result] += 1
            edited = (
                (tool in ("edit_file", "write_file") and ok and _targets_source(tool, args))
                or result == "EDIT APPLIED"
                or (command and ok and not result and _writes_source(command, patched))
            )
            if edited and first_edit is None:
                first_edit = counted

    nudges = sum((s.get("extra") or {}).get("event_type") == "continuation_nudge" for s in steps)
    agent_error = str(run.get("agent_error") or "")
    context_errors = [c for c in llm_calls if not c.get("ok") and re.search(r"context|max_model_len|too long", str(c.get("error")), re.I)]
    if budget_refused or "tool call budget" in agent_error.lower():
        stop = "calls"  # the call budget ran out first, even if a submit loop then hit time or turns
    elif "timeout" in agent_error.lower():
        stop = "time"
    elif "turn" in agent_error.lower():
        stop = "turns"
    elif context_errors:
        stop = "context-error"
    elif submitted:
        stop = "submitted"
    elif nudges >= 3:
        stop = "nudge-limit"
    else:
        stop = "other"

    patch = run.get("patch") or ""
    created = new_files(patch)
    prompts = [c.get("prompt_tokens") or 0 for c in llm_calls if c.get("has_tools")]
    if not prompts:
        prompts = [(s.get("metrics") or {}).get("prompt_tokens") or 0 for s in steps]
    return {
        "task": task,
        "repo": run.get("repo"),
        "resolved": bool(run.get("resolved")),
        "patch_nonempty": any(is_source(p, created) for p in changed_files(patch)),
        "agent_seconds": run.get("agent_seconds"),
        "stop_reason": stop,
        "tool_calls": run.get("tool_calls_used", counted),
        "first_edit_call": first_edit,
        "malformed_calls": sum(f["task"] == task and f["class"] != "outside-workspace" for f in failures),
        "edit_file_calls": edit_calls,
        "edit_file_failures": edit_failures,
        "heredoc_applied": heredoc["EDIT APPLIED"],
        "heredoc_already": heredoc["ALREADY APPLIED"],
        "heredoc_not_found": heredoc["NOT FOUND"],
        "heredoc_none": heredoc["none"],
        "repeat_streak": best_streak,
        "compactions": len(read_jsonl(results_dir / "compactions" / f"{task}.jsonl")),
        "max_prompt_tokens": max(prompts, default=0),
        "test_runs": test_runs,
        "nudges": nudges,
    }


def all_metrics(results_dir: Path) -> list[dict]:
    failures = classify_results(results_dir)
    return [task_metrics(results_dir, run, failures) for run in read_jsonl(results_dir / "runs.jsonl")]


def headline(rows: list[dict], cap_seconds: float = 420) -> dict:
    n = len(rows)
    edited = [r["first_edit_call"] for r in rows if r["first_edit_call"] is not None]
    seconds = sorted(r["agent_seconds"] for r in rows if r["agent_seconds"] is not None)
    calls = sum(r["tool_calls"] or 0 for r in rows)
    edit_calls = sum(r["edit_file_calls"] for r in rows)
    heredocs = sum(r["heredoc_applied"] + r["heredoc_already"] + r["heredoc_not_found"] + r["heredoc_none"] for r in rows)
    return {
        "tasks": n,
        "resolved": sum(r["resolved"] for r in rows),
        "patch_rate": round(sum(r["patch_nonempty"] for r in rows) / n, 2),
        "no_source_edit_share": round(sum(r["first_edit_call"] is None for r in rows) / n, 2),
        "median_first_edit": statistics.median(edited) if edited else None,
        "first_edit_by_12_share": round(sum(c <= 12 for c in edited) / len(edited), 2) if edited else None,
        "malformed_per_call": round(sum(r["malformed_calls"] for r in rows) / calls, 3) if calls else None,
        "edit_file_failure_rate": round(sum(r["edit_file_failures"] for r in rows) / edit_calls, 2) if edit_calls else None,
        "heredoc_no_result_share": round(sum(r["heredoc_none"] for r in rows) / heredocs, 2) if heredocs else None,
        "compactions_per_task": round(sum(r["compactions"] for r in rows) / n, 2),
        "context_errors": sum(r["stop_reason"] == "context-error" for r in rows),
        "time_cap_share": round(sum(s >= cap_seconds - 1 for s in seconds) / len(seconds), 2) if seconds else None,
        "agent_seconds_mean": round(statistics.mean(seconds), 1) if seconds else None,
        "agent_seconds_p95": seconds[max(0, round(0.95 * len(seconds)) - 1)] if seconds else None,
        "stop_reasons": dict(Counter(r["stop_reason"] for r in rows)),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results_dir", type=Path)
    parser.add_argument("--csv", type=Path, help="write the per-task table to this CSV file")
    parser.add_argument("--cap-seconds", type=float, default=420)
    args = parser.parse_args(argv)
    rows = all_metrics(args.results_dir)
    if args.csv:
        with args.csv.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
    print("| " + " | ".join(COLUMNS) + " |")
    print("|" + " :--- |" * len(COLUMNS))
    for r in rows:
        print("| " + " | ".join("" if r[c] is None else str(r[c]) for c in COLUMNS) + " |")
    print()
    for key, value in headline(rows, args.cap_seconds).items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
