"""Offline tests for trace_metrics.py on a hand-built results folder.

Run: python3 -m pytest experiments/experiment-01/tools/tests
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from trace_metrics import _heredoc_result, all_metrics, headline, is_source  # noqa: E402

PATCH = """diff --git a/pkg/mod.py b/pkg/mod.py
--- a/pkg/mod.py
+++ b/pkg/mod.py
@@ -1 +1 @@
-x = 1
+x = 2
diff --git a/repro.py b/repro.py
new file mode 100644
--- /dev/null
+++ b/repro.py
@@ -0,0 +1 @@
+print(1)
"""


def step(tool, args, obs, event="thinking"):
    return {"source": "agent", "extra": {"event_type": event},
            "tool_calls": [{"function_name": tool, "arguments": args}],
            "observation": {"content": json.dumps(obs)}}


def ok_cmd(stdout=""):
    return {"status": "ok", "stdout": stdout, "stderr": "", "exit_code": 0}


def build(tmp_path):
    for sub in ("traces", "llm_calls", "compactions"):
        (tmp_path / sub).mkdir()
    steps = [
        step("run_command", {"command": "grep -n x pkg/mod.py"}, ok_cmd("1:x = 1")),           # 1
        step("get_status", {}, {"status": "ok"}),                                                # free
        step("write_file", {"filepath": "/tmp/r.py", "content": "x"},
             {"status": "error", "error_type": "FileWriteError",
              "error_message": "Path traversal detected: '/tmp/r.py' escapes workspace root."}),  # 2
        step("write_file", {"filepath": "repro.py", "content": "print(1)"}, {"status": "ok"}),  # 3, scratch
        step("run_command", {"command": "python3 -c \"open('/tmp/t','w').write('a')\""}, ok_cmd()),  # 4
        step("read_file", {"filepath": "pkg/mod.py", 'start_line"': 1}, {"status": "ok"}),     # 5, malformed
        step("read_file", {"filepath": "pkg/mod.py", 'start_line"': 1}, {"status": "ok"}),     # 6, repeat
        step("edit_file", {"filepath": "pkg/mod.py", "old_string": "x = 1", "new_string": "x = 2"},
             {"status": "ok"}),                                                                  # 7, first edit
        step("run_command", {"command": "python3 -m pytest tests/test_mod.py -q -x | tail -5"}, ok_cmd()),  # 8
        step("run_command", {"command": "python3 - <<'EOF'\n...\nEOF"}, ok_cmd("ALREADY APPLIED\n")),  # 9
        step("edit_file", {"filepath": "pkg/mod.py", "old_string": "a", "new_string": "b"},
             {"status": "error", "error_type": "BudgetExceeded"}),                              # refused
        step("submit_patch", {}, {"status": "ok"}),
    ]
    (tmp_path / "traces" / "trace_demo_1.json").write_text(json.dumps({"steps": steps}))
    llm = [{"ok": True, "has_tools": True, "prompt_tokens": p, "tool_calls": [{}]} for p in (3000, 15000, 9000)]
    (tmp_path / "llm_calls" / "demo_1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in llm))
    (tmp_path / "compactions" / "demo_1.jsonl").write_text('{"n_events": 9}\n')
    run = {"id": "demo_1", "repo": "o/pkg", "resolved": True, "patch": PATCH, "agent_seconds": 200.0,
           "tool_calls_used": 9, "agent_error": None}
    (tmp_path / "runs.jsonl").write_text(json.dumps(run) + "\n")


def test_metrics_on_hand_built_task(tmp_path):
    build(tmp_path)
    [row] = all_metrics(tmp_path)
    assert row["first_edit_call"] == 7          # not the /tmp write, the scratch file or the tempfile command
    assert row["stop_reason"] == "calls"        # a call was refused after the budget ran out
    assert row["tool_calls"] == 9
    assert row["malformed_calls"] == 2          # two quote-in-key reads; outside-workspace isn't malformed
    assert row["edit_file_calls"] == 1 and row["edit_file_failures"] == 0
    assert row["heredoc_already"] == 1 and row["heredoc_none"] == 0
    assert row["repeat_streak"] == 2
    assert row["test_runs"] == 1
    assert row["compactions"] == 1
    assert row["max_prompt_tokens"] == 15000
    assert row["patch_nonempty"] is True


def test_headline(tmp_path):
    build(tmp_path)
    h = headline(all_metrics(tmp_path))
    assert h["resolved"] == 1 and h["first_edit_by_12_share"] == 1.0 and h["context_errors"] == 0


def test_is_source():
    assert is_source("fastapi/routing.py")
    assert not is_source("tests/test_routing.py")
    assert not is_source("docs_src/app/tutorial001.py")
    assert not is_source("repro.py", {"repro.py"})
    assert is_source("setup.py")


def test_heredoc_result_needs_python_reading_the_heredoc():
    assert _heredoc_result("python3 - <<'EOF'\nx\nEOF", "EDIT APPLIED") == "EDIT APPLIED"
    assert _heredoc_result("python3 <<EOF\nx\nEOF", "") == "none"
    # fastapi_14964 (30-task run): a scratch file written by cat, then run
    assert _heredoc_result("cat <<EOF > t.py\nx\nEOF\npython3 t.py", "ok") is None


def test_call_refusal_wins_over_a_later_timeout(tmp_path):
    # fastapi_9425 (30-task run): call cap, then a submit_patch loop until the time cap
    build(tmp_path)
    run = json.loads((tmp_path / "runs.jsonl").read_text())
    run["agent_error"] = "Agent exceeded session timeout (7.0 min)"
    (tmp_path / "runs.jsonl").write_text(json.dumps(run) + "\n")
    [row] = all_metrics(tmp_path)
    assert row["stop_reason"] == "calls"
