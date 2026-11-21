"""Check every experiment 05 bundle's prompt against our prompt rules and print the bundle hashes.

    python3 build_bundles.py

The hash is the one the submit-<arm>.ipynb notebooks compute: a deterministic zip with sorted
entries, fixed timestamps, mode 0644 and no compression. It is the same scheme as experiments 02 and 03,
so bundles/p2-eight-minutes hashes to d630add91fc9, as it did in experiments 03 and 04.
"""

from __future__ import annotations

import hashlib
import re
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Prompt rules from experiment 01's section 3: no brackets, double quotes or backticks, no
# "never do X" phrasing (746502), and no longer than Budget-Fit's prompt. The pinned issue
# is the only template variable allowed.
PROMPT_FILES = ['prompts/system.md', 'prompts/conductor.md', 'sub_agents/solve.md', 'sub_agents/spec.md', 'sub_agents/check.md']
BUDGET_FIT_CHARS = 4677


def bundle_sha256(src: Path) -> str:
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / 'bundle.zip'
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_STORED) as zf:
            for file in sorted(p for p in src.rglob('*') if p.is_file()):
                info = zipfile.ZipInfo(file.relative_to(src).as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.create_system = 3
                zf.writestr(info, file.read_bytes())
        return hashlib.sha256(path.read_bytes()).hexdigest()


def check_prompt(arm: str, path: Path) -> list[str]:
    text = path.read_text(encoding='utf-8')
    allowed = text
    for var in ('{problem_description}', '{spec?}', '{report?}', '{check?}'):   # session state the agents read
        allowed = allowed.replace(var, '')
    errors = []
    for ch, what in (('{', 'brace'), ('}', 'brace'), ('[', 'bracket'), (']', 'bracket'),
                     ('"', 'double quote'), ('`', 'backtick')):
        if ch in allowed:
            errors.append(f'{arm}: contains a {what}')
    if re.search(r'\bnever\b', text, flags=re.I):
        errors.append(f'{arm}: uses "never"')
    if re.search(r'^\s*python3', text, flags=re.M):
        errors.append(f'{arm}: a line starts with python3 (the restart defect D2 fixed)')
    if len(text) > BUDGET_FIT_CHARS:
        errors.append(f"{arm}: {len(text)} characters, over Budget-Fit's {BUDGET_FIT_CHARS}")
    print(f'  {arm}: prompt {len(text)} characters')
    return errors


def main() -> int:
    errors = []
    for arm_dir in sorted((HERE / 'bundles').iterdir()):
        sub = arm_dir / 'submission'
        if not sub.is_dir():
            continue
        for rel in PROMPT_FILES:
            if (sub / rel).is_file():
                errors += check_prompt(f'{arm_dir.name}/{rel}', sub / rel)
        print(f'{arm_dir.name}: {bundle_sha256(sub)}')
    for e in errors:
        print('ERROR', e)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
