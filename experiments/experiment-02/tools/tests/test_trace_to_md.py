"""Offline tests for trace_to_md.py on a hand-built results folder.

Run: python3 -m pytest experiments/experiment-02/tools/tests
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from trace_to_md import fence, main  # noqa: E402


def step(tool, args, obs, ts, message=""):
    return {"source": "agent", "message": message,
            "extra": {"event_type": "thinking", "author": "coder", "timestamp": ts},
            "tool_calls": [{"function_name": tool, "arguments": args}],
            "observation": {"content": json.dumps(obs)}}


def test_renders_steps_numbers_and_grader(tmp_path):
    for sub in ("traces", "llm_calls", "compactions"):
        (tmp_path / sub).mkdir()
    steps = [
        {"source": "user", "message": "Fix it", "extra": {"timestamp": 100.0}},
        step("run_command", {"command": "grep -r x pkg/"},
             {"status": "error", "error_type": "CommandError", "error_message": "",
              "details": {"stdout": "", "stderr": "", "exit_code": 1}}, 101.0, "Search first."),
        step("edit_file", {"filepath": "pkg/mod.py", "old_string": "a\n", "new_string": "b\n"},
             {"status": "ok", "diff": "-a\n+b\n", "budget_warning": "Only 1 left"}, 102.0),
        step("edit_file", {"filepath": "pkg/mod.py"},
             {"status": "error", "error_type": "BudgetExceeded", "error_message": "spent"}, 103.0),
        step("submit_patch", {}, {"status": "ok", "patch_size": 10}, 104.0),
        {"source": "agent", "message": "Done.", "extra": {"event_type": "final", "author": "coder",
                                                          "timestamp": 105.0}},
    ]
    (tmp_path / "traces" / "trace_t1.json").write_text(json.dumps({"steps": steps}))
    (tmp_path / "compactions" / "t1.jsonl").write_text(
        json.dumps({"t": 101.5, "n_events": 4, "summary": "so far", "prompt_tokens": 9,
                    "summary_tokens": 3}) + "\n")
    test_output = "x\n=== short test summary info ===\nFAILED tests/test_a.py::test_b - boom\n1 failed in 0.1s\n"
    (tmp_path / "runs.jsonl").write_text(json.dumps({
        "id": "t1", "repo": "o/r", "resolved": False, "test_exit_code": 1, "tool_calls_used": 2,
        "patch": "diff --git a/pkg/mod.py b/pkg/mod.py\n", "result": {"test_output": test_output}}) + "\n")

    out = tmp_path / "md"
    assert main([str(tmp_path), str(out), "--title", "Run: "]) == 0
    text = (out / "t1.md").read_text()

    assert text.startswith("# Run: t1")
    assert "### 1. `run_command` · call 1 · coder" in text
    assert "### 2. `edit_file` · call 2 · coder" in text
    assert "### 3. `edit_file` · refused, budget spent · coder" in text
    assert "### 4. `submit_patch` · free · coder" in text
    assert "### 5. Final reply · coder" in text
    assert "**error** · `error_type`: CommandError · `exit_code`: 1" in text
    assert "> Search first." in text
    assert "> ⚠️ Budget: Only 1 left" in text
    assert text.index("Context compacted") < text.index("### 2.")
    assert "FAILED tests/test_a.py::test_b - boom" in text
    assert "| [t1](t1.md) | no |" in (out / "README.md").read_text()


def test_fence_outlasts_backticks_inside():
    assert fence("a ``` b").startswith("````\n")
    assert fence("plain", "python") == "```python\nplain\n```"
