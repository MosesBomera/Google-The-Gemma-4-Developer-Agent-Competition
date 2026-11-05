"""Reference version of the heredoc editor the experiment 01 prompt describes (plan task 2.6).

The prompt describes this editor in prose only. This file shows the prose can be
implemented in about ten lines, and gives classify_call_failures.py the outputs to
expect. It is never shipped in submission.zip.

Usage: python3 heredoc_reference.py FILE OLD_TEXT_FILE NEW_TEXT_FILE
"""

import sys
from pathlib import Path


def apply_edit(path: Path, old: str, new: str) -> str:
    """Replace old with new if old occurs exactly once; return the line the prompt says to print."""
    text = path.read_text()
    if text.count(old) == 1:
        path.write_text(text.replace(old, new))
        return "EDIT APPLIED"
    if old not in text and new in text:
        return "ALREADY APPLIED"
    return "NOT FOUND"


if __name__ == "__main__":
    file, old_file, new_file = map(Path, sys.argv[1:4])
    print(apply_edit(file, old_file.read_text(), new_file.read_text()))
