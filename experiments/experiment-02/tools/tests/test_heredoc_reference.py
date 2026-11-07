"""Offline tests for heredoc_reference.py. Run: python3 -m pytest experiments/experiment-01/tools/tests"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from heredoc_reference import apply_edit  # noqa: E402

SOURCE = 'def f(x):\n    """Return x."""\n    return x\n\n\ndef g(x):\n    return x\n'


def write(tmp_path, text=SOURCE):
    path = tmp_path / "mod.py"
    path.write_text(text)
    return path


def test_unique_old_text_is_replaced(tmp_path):
    path = write(tmp_path)
    assert apply_edit(path, '"""Return x."""', '"""Return x, doubled."""') == "EDIT APPLIED"
    assert '"""Return x, doubled."""' in path.read_text()


def test_second_run_reports_already_applied(tmp_path):
    path = write(tmp_path)
    old, new = '    """Return x."""\n', '    """Return x, with a \'quote\' and `ticks`."""\n'
    assert apply_edit(path, old, new) == "EDIT APPLIED"
    after = path.read_text()
    assert apply_edit(path, old, new) == "ALREADY APPLIED"
    assert path.read_text() == after


def test_ambiguous_old_text_changes_nothing(tmp_path):
    path = write(tmp_path)
    assert apply_edit(path, "    return x\n", "    return x * 2\n") == "NOT FOUND"
    assert path.read_text() == SOURCE


def test_missing_old_text_changes_nothing(tmp_path):
    path = write(tmp_path)
    assert apply_edit(path, "return y", "return z") == "NOT FOUND"
    assert path.read_text() == SOURCE


def test_trailing_stray_backtick_is_not_found(tmp_path):
    # The bad-string-close signature: the model closes a value with a backtick that
    # becomes part of the old text, so it no longer matches the file.
    path = write(tmp_path)
    assert apply_edit(path, '    """Return x."""`', '    """Return x, doubled."""') == "NOT FOUND"
    assert path.read_text() == SOURCE


def test_trailing_stray_backtick_in_new_text_is_applied_verbatim(tmp_path):
    # A stray backtick in the new text is written as is; the edit reports success and
    # the following syntax check or test run has to catch it.
    path = write(tmp_path)
    assert apply_edit(path, '    """Return x."""', '    """Return x, doubled."""`') == "EDIT APPLIED"
    assert '"""Return x, doubled."""`' in path.read_text()


def test_command_line(tmp_path):
    path = write(tmp_path)
    (tmp_path / "old").write_text("def g(x):\n    return x\n")
    (tmp_path / "new").write_text("def g(x):\n    return -x\n")
    script = Path(__file__).resolve().parents[1] / "heredoc_reference.py"
    out = subprocess.run([sys.executable, str(script), str(path), str(tmp_path / "old"), str(tmp_path / "new")],
                         capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "EDIT APPLIED"
    assert "return -x" in path.read_text()
