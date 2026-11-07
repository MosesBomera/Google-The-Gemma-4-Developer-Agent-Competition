"""Offline tests for classify_call_failures.py, on hand-written examples of each class.

Run: python3 -m pytest experiments/experiment-01/tools/tests
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from classify_call_failures import classify_call, classify_results  # noqa: E402

OK = {"status": "ok"}
MISSING = {"error": "Invoking `edit_file()` failed as the following mandatory input parameters are not present:\nold_string"}
COMMAND_FAILED = {"status": "error", "error_type": "CommandError", "stdout": "", "exit_code": 1}
BUDGET = {"status": "error", "error_type": "BudgetExceeded", "error_message": "Tool call budget exhausted (28 calls)"}


def test_sound_calls_are_not_classified():
    assert classify_call("read_file", {"filepath": "a.py", "start_line": 1, "end_line": 80}, OK) is None
    assert classify_call("edit_file", {"filepath": "a.py", "old_string": "x = 1", "new_string": "x = 2"}, OK) is None


def test_failed_command_and_budget_refusal_are_not_call_failures():
    assert classify_call("run_command", {"command": "grep -n foo a.py"}, COMMAND_FAILED) is None
    assert classify_call("edit_file", {"filepath": "a.py", "old_string": "a", "new_string": "b"}, BUDGET) is None


def test_756051_signature_value_turned_key():
    # The 51-call signature: new_string closed with a backtick swallows old_string,
    # whose value becomes a key.
    args = {"filepath": "m.py", "new_string": "y = 2`,old_string:", "class C(TypedDict, total=False)": '`<|"|>'}
    assert classify_call("edit_file", args, MISSING) == "bad-string-close"


def test_shakedown_signature_filepath_swallows_new_string():
    # fastapi_13713, calls 25 and 26.
    args = {"filepath": "fastapi/applications.py`,new_string:",
            "self.license_info = license_info\n        self.external_docs = external_docs\n<|\"|>,old_string":
                "        self.license_info = license_info\n"}
    assert classify_call("edit_file", args, MISSING) == "bad-string-close"


def test_shakedown_signature_content_swallows_filepath():
    # fastapi_9555: a code fence closes the content and swallows filepath.
    args = {"content": 'print("ok")\n```,filepath:'}
    assert classify_call("write_file", args, {"error": "missing filepath"}) == "bad-string-close"


def test_new_string_containing_old_string_label():
    args = {"filepath": "m.py", "new_string": "y = 2\nold_string: x = 1"}
    assert classify_call("edit_file", args, MISSING) == "bad-string-close"


def test_quote_in_key_is_classified_even_when_the_tool_succeeds():
    args = {"filepath": "fastapi/applications.py", 'start_line"': 151, 'end_line"': 250}
    assert classify_call("read_file", args, OK) == "quote-in-key"


def test_plain_quoted_value():
    args = {"filepath": '"fastapi/applications.py'}
    assert classify_call("read_file", args, {"status": "error", "error_type": "FileNotFound"}) == "plain-quoted"


def test_array_for_string_counts_even_on_success():
    assert classify_call("run_command", {"command": ["grep", "x[0]"]}, OK) == "array-for-string"


def test_unknown_argument():
    assert classify_call("read_file", {"filepath": "a.py", "total_lines": 100}, OK) == "unknown-arg"


def test_applied_then_bash_error():
    obs = {"status": "error", "error_type": "CommandError", "exit_code": 2,
           "stdout": "EDIT APPLIED\n", "stderr": "bash: line 12: unexpected EOF while looking for matching ``'"}
    assert classify_call("run_command", {"command": "python3 - <<'EOF'\n...\nEOF`"}, obs) == "applied-then-bash-error"


def test_outside_workspace():
    obs = {"status": "error", "error_type": "FileWriteError",
           "error_message": "Path traversal detected: '/tmp/repro.py' escapes workspace root."}
    assert classify_call("write_file", {"filepath": "/tmp/repro.py", "content": "x"}, obs) == "outside-workspace"


def test_other_rejection_keeps_raw_text(tmp_path):
    obs = {"status": "error", "error_type": "EditError", "error_message": "old_string not found"}
    assert classify_call("edit_file", {"filepath": "a.py", "old_string": "zzz", "new_string": "y"}, obs) == "other"


def test_classify_results_reads_traces_and_unparsed_calls(tmp_path):
    (tmp_path / "traces").mkdir()
    (tmp_path / "llm_calls").mkdir()
    steps = [
        {"source": "agent", "tool_calls": [{"function_name": "run_command", "arguments": {"command": "ls"}}],
         "observation": {"content": json.dumps({"status": "ok", "stdout": "a.py", "exit_code": 0})}},
        {"source": "agent", "tool_calls": [{"function_name": "get_status", "arguments": {}}],
         "observation": {"content": json.dumps({"status": "ok"})}},
        {"source": "agent", "tool_calls": [{"function_name": "write_file",
                                            "arguments": {"filepath": "/tmp/r.py", "content": "x"}}],
         "observation": {"content": json.dumps({"status": "error", "error_type": "FileWriteError",
                                                "error_message": "Path traversal detected: '/tmp/r.py' escapes workspace root."})}},
    ]
    (tmp_path / "traces" / "trace_demo_1.json").write_text(json.dumps({"steps": steps}))
    llm = [
        {"ok": True, "has_tools": True, "tool_calls": [{"name": "run_command", "arguments": "{}"}], "content": None},
        {"ok": True, "has_tools": True, "tool_calls": [], "finish_reason": "stop",
         "content": '<|tool_call>call edit_file{filepath:<|"|>a.py<|"|>,new_string:<|"|>y'},
        {"ok": True, "has_tools": True, "tool_calls": [], "content": "The fix is done."},
    ]
    (tmp_path / "llm_calls" / "demo_1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in llm))
    rows = classify_results(tmp_path)
    assert [(r["class"], r["call"]) for r in rows] == [("outside-workspace", 2), ("unparsed", None)]
