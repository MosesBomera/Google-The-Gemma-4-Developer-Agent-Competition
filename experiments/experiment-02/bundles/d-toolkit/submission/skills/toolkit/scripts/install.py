"""install.py: copy the toolkit into the task's repository, under .git/g4t.

run_skill_script unpacks the skill into a temporary directory, runs this script there
and then deletes the directory. So this script copies its sibling files to a fixed
place inside the repository's .git folder. That is never part of the patch, always
writable, and its /workspace path is the same in the scorer's Docker sandbox and in the
local subprocess sandbox. Safe to run more than once.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = ('check.py', 'twins.py', 'outline.py', 'finish.py', 'g4t_common.py')


def find_root() -> Path | None:
    # The wrapper that runs this script lives in the repository root, and the shell
    # that started it was there too.
    cands = [os.environ.get('PWD'), sys.path[0] if sys.path else None, '/workspace']
    for cand in cands:
        try:
            if not cand or not Path(cand).is_dir():
                continue
            out = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=cand,
                                 capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.SubprocessError):
            continue
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    return None


def main() -> None:
    root = find_root()
    if root is None:
        print('TOOLKIT NOT INSTALLED: no git repository found')
        sys.exit(1)
    dest = root / '.git' / 'g4t'
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in TOOLS:
        if (HERE / name).is_file():
            shutil.copy2(HERE / name, dest / name)
            copied.append(name)
    vendor = HERE / 'vendor'
    if vendor.is_dir():
        shutil.copytree(vendor, dest / 'vendor', dirs_exist_ok=True)
    print(f"TOOLKIT READY in {dest}: {', '.join(n for n in copied if n != 'g4t_common.py')}")


if __name__ == '__main__':
    main()
