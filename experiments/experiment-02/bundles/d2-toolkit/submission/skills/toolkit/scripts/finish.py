"""finish.py: clean up before submit_patch and show what the patch will contain.

Deletes new files that are clearly scratch work (repro*, reproduce*, scratch*, debug*,
tmp*, temp*, and new non-Python files at the repository root such as out.txt). It never
touches tracked files, and it keeps any other new file, so a new module stays in.
Then it lists what the patch will contain. Edits to tests and test configuration are
listed separately, because the grader discards them. Last, it runs check.py's quick
checks (compile, new undefined names, import), so a patch that breaks the package is
caught here even when check.py was skipped.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from check import static_checks  # noqa: E402
from g4t_common import changed_source_files, emit, find_root, git, is_test_path  # noqa: E402

SCRATCH = re.compile(r'^(repro|reproduce|scratch|debug|tmp|temp)([_\-.\d].*)?\.(py|txt|log|out|json|sh)$', re.I)


def main() -> None:
    root = find_root()
    untracked = git(root, 'ls-files', '--others', '--exclude-standard').split()
    removed, kept_new = [], []
    for rel in untracked:
        path = Path(rel)
        scratch = bool(SCRATCH.match(path.name)) or (len(path.parts) == 1 and path.suffix != '.py')
        if scratch and (root / rel).is_file():
            (root / rel).unlink()
            removed.append(rel)
        else:
            kept_new.append(rel)
    changed = git(root, 'diff', '--name-only', 'HEAD').split()
    source = [f for f in changed if not is_test_path(f)]
    discarded = [f for f in changed + kept_new if is_test_path(f)]
    new_source = [f for f in kept_new if not is_test_path(f)]
    lines = []
    if removed:
        lines.append('Removed scratch files: ' + ', '.join(removed))
    lines.append('Changed source files: ' + (', '.join(source) or 'none'))
    if new_source:
        lines.append('New files in the patch: ' + ', '.join(new_source))
    if discarded:
        lines.append('Test or config edits, which the grader discards: ' + ', '.join(discarded))
    stat = git(root, 'diff', '--stat', 'HEAD', '--', *source) if source else ''
    if stat.strip():
        lines.append(stat.rstrip())
    if not (source or new_source):
        emit(lines, 'FINISH: the patch has no source change yet')
        return
    check_lines, problems = static_checks(root, changed_source_files(root))
    if problems:
        lines += check_lines[1:]
        emit(lines, 'FINISH: NOT READY, CHECK FAIL: ' + '; '.join(dict.fromkeys(problems))
             + '. Fix it, then run finish.py again')
    else:
        emit(lines, 'FINISH: ready for submit_patch (compiles and imports)')


if __name__ == '__main__':
    main()
