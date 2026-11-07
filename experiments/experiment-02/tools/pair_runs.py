"""Pair two agent runs on the same tasks: wins, losses and arm B's mechanism checks (plan section 7).

    python3 pair_runs.py BASE_AGENT_DIR ARM_AGENT_DIR [--json OUT]

Each directory is a results folder's agent/ part: runs.jsonl, traces/, llm_calls/.
The metrics here are the plan's task 1.1 additions that arm B's verdict needs:

  long_turns               model calls with more than 2,048 completion tokens
  submit_loops             submit_patch calls after the first successful one
  checked_after_edit       a pytest run or an import check within 3 counted calls after
                           the first source edit (trace_metrics.first_edit_call)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify_call_failures import FREE_TOOLS, classify_results, is_budget_refusal, parse_observation  # noqa: E402
from trace_metrics import all_metrics, read_jsonl  # noqa: E402

_CHECK = re.compile(r"\bpytest\b|python[\d.]*\s+-c\s+.{0,3}import\b|\bcheck\.py\b")


def extra_metrics(results_dir: Path, task: str, first_edit: int | None) -> dict:
    trace = results_dir / "traces" / f"trace_{task}.json"
    steps = json.loads(trace.read_text()).get("steps", []) if trace.exists() else []
    counted = 0
    submits_ok = submit_loops = 0
    checked = False
    for step in steps:
        for call in step.get("tool_calls") or []:
            tool, args = call.get("function_name"), call.get("arguments") or {}
            args = args if isinstance(args, dict) else {}
            obs = parse_observation(step)
            if tool == "submit_patch":
                if submits_ok:
                    submit_loops += 1
                elif obs.get("status") == "ok" or obs.get("patch_submitted"):
                    submits_ok = 1
            if is_budget_refusal(obs) or tool in FREE_TOOLS:
                continue
            counted += 1
            command = str(args.get("command", "")) if tool == "run_command" else ""
            if first_edit is not None and first_edit < counted <= first_edit + 3 and _CHECK.search(command):
                checked = True
    calls = read_jsonl(results_dir / "llm_calls" / f"{task}.jsonl")
    long_turns = [c for c in calls if (c.get("completion_tokens") or 0) > 2048]
    return {
        "long_turns": len(long_turns),
        "long_turn_seconds": round(sum(c.get("seconds") or 0 for c in long_turns), 1),
        "submit_loops": submit_loops,
        "checked_after_edit": checked,
    }


def run_rows(results_dir: Path) -> dict[str, dict]:
    rows = {}
    for r in all_metrics(results_dir):
        r.update(extra_metrics(results_dir, r["task"], r["first_edit_call"]))
        rows[r["task"]] = r
    return rows


def summary(rows: dict[str, dict], failures: list[dict]) -> dict:
    vals = list(rows.values())
    edited = [r for r in vals if r["first_edit_call"] is not None]
    failed_edited = [r for r in edited if not r["resolved"]]
    outside = sum(f["class"] == "outside-workspace" for f in failures)
    return {
        "resolved": sum(r["resolved"] for r in vals),
        "no_source_edit": len(vals) - len(edited),
        "first_edit_by_10": f"{sum(r['first_edit_call'] <= 10 for r in edited)} of {len(edited)}",
        "first_edit_by_12": f"{sum(r['first_edit_call'] <= 12 for r in edited)} of {len(edited)}",
        "long_turns": sum(r["long_turns"] for r in vals),
        "long_turn_seconds": round(sum(r["long_turn_seconds"] for r in vals), 1),
        "time_cap_tasks": sum(r["stop_reason"] == "time" for r in vals),
        "outside_workspace": outside,
        "submit_loop_tasks": sum(r["submit_loops"] > 0 for r in vals),
        "submit_loop_calls": sum(r["submit_loops"] for r in vals),
        "edited_failures_unchecked": f"{sum(not r['checked_after_edit'] for r in failed_edited)} of {len(failed_edited)}",
        "agent_seconds_total": round(sum(min(r["agent_seconds"] or 0, 420) for r in vals), 1),
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("base", type=Path)
    p.add_argument("arm", type=Path)
    p.add_argument("--json", type=Path)
    a = p.parse_args(argv)
    base, arm = run_rows(a.base), run_rows(a.arm)
    common = sorted(set(base) & set(arm))
    wins = [t for t in common if arm[t]["resolved"] and not base[t]["resolved"]]
    losses = [t for t in common if base[t]["resolved"] and not arm[t]["resolved"]]
    out = {
        "tasks": len(common),
        "wins": wins,
        "losses": losses,
        "base": summary(base, classify_results(a.base)),
        "arm": summary(arm, classify_results(a.arm)),
        "per_task": {t: {k: (base[t][k], arm[t][k]) for k in
                         ("resolved", "first_edit_call", "stop_reason", "agent_seconds", "long_turns",
                          "submit_loops", "checked_after_edit")} for t in common},
    }
    print(f"tasks {len(common)}  wins {len(wins)} {wins}  losses {len(losses)} {losses}")
    print(f"{'measure':28} {'base':>12} {'arm':>12}")
    for k in out["base"]:
        print(f"{k:28} {str(out['base'][k]):>12} {str(out['arm'][k]):>12}")
    if a.json:
        a.json.write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
