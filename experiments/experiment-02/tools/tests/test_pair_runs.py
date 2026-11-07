"""Offline tests for pair_runs.py on two hand-built results folders.

Run: python3 -m pytest experiments/experiment-02/tools/tests
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pair_runs import main, run_rows  # noqa: E402

PATCH = "diff --git a/pkg/mod.py b/pkg/mod.py\n--- a/pkg/mod.py\n+++ b/pkg/mod.py\n@@ -1 +1 @@\n-x = 1\n+x = 2\n"


def step(tool, args, obs):
    return {"source": "agent", "extra": {"event_type": "thinking"},
            "tool_calls": [{"function_name": tool, "arguments": args}],
            "observation": {"content": json.dumps(obs)}}


def ok_cmd():
    return {"status": "ok", "stdout": "", "stderr": "", "exit_code": 0}


EDIT = ("edit_file", {"filepath": "pkg/mod.py", "old_string": "x = 1", "new_string": "x = 2"}, {"status": "ok"})


def build(root: Path, task: str, resolved: bool, steps: list, completions: list[int]):
    for sub in ("traces", "llm_calls", "compactions"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    (root / "traces" / f"trace_{task}.json").write_text(json.dumps({"steps": [step(*s) for s in steps]}))
    llm = [{"ok": True, "has_tools": True, "prompt_tokens": 1000, "completion_tokens": c, "seconds": c / 40}
           for c in completions]
    (root / "llm_calls" / f"{task}.jsonl").write_text("".join(json.dumps(c) + "\n" for c in llm))
    with (root / "runs.jsonl").open("a") as f:
        f.write(json.dumps({"id": task, "repo": "o/r", "resolved": resolved, "patch": PATCH,
                            "agent_seconds": 100.0, "tool_calls_used": len(steps)}) + "\n")


def test_metrics_and_pairing(tmp_path, capsys):
    base, arm = tmp_path / "base", tmp_path / "arm"
    grep = ("run_command", {"command": "grep -n x pkg/mod.py"}, ok_cmd())
    late_test = ("run_command", {"command": "python3 -m pytest tests -q"}, ok_cmd())
    submit = ("submit_patch", {}, {"status": "ok", "patch_submitted": True})
    # Base t1: edit at call 2, a test only at call 6 (not within 3), two loops after submitting.
    build(base, "t1", False, [grep, EDIT, grep, grep, grep, late_test, submit, submit, submit], [100, 3000])
    # Base t2 resolved, arm t2 not: a loss. Arm t1 resolved: a win.
    build(base, "t2", True, [EDIT, submit], [100])
    # Arm t1: an import check right after the edit, one submit, no long turns.
    build(arm, "t1", True, [grep, EDIT, ("run_command", {"command": "python -c 'import pkg'"}, ok_cmd()), submit], [100])
    build(arm, "t2", False, [grep, grep], [2049])

    b, a = run_rows(base), run_rows(arm)
    assert (b["t1"]["first_edit_call"], b["t1"]["checked_after_edit"], b["t1"]["submit_loops"]) == (2, False, 2)
    assert (b["t1"]["long_turns"], b["t1"]["long_turn_seconds"]) == (1, 75.0)
    assert (a["t1"]["checked_after_edit"], a["t1"]["submit_loops"], a["t1"]["long_turns"]) == (True, 0, 0)
    assert a["t2"]["first_edit_call"] is None and a["t2"]["long_turns"] == 1

    out = tmp_path / "pair.json"
    assert main([str(base), str(arm), "--json", str(out)]) == 0
    pair = json.loads(out.read_text())
    assert (pair["wins"], pair["losses"]) == (["t1"], ["t2"])
    assert pair["base"]["submit_loop_tasks"] == 1 and pair["arm"]["no_source_edit"] == 1
    assert pair["base"]["edited_failures_unchecked"] == "1 of 1"
    assert "wins 1" in capsys.readouterr().out
