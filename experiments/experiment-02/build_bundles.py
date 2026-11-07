"""Build the toolkit arms' skills from toolkit/, check every bundle's prompts, print the bundle hashes.

    python3 build_bundles.py           rebuild bundles/<toolkit arm>/submission/skills/toolkit/scripts
    python3 build_bundles.py --check   only check that the built copy matches toolkit/

The hash is the one the run-<arm>.ipynb notebooks and submit.ipynb compute: a deterministic zip with
sorted entries, fixed timestamps and no compression.
"""

from __future__ import annotations

import filecmp
import hashlib
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLKIT = HERE / 'toolkit'
# Every toolkit arm ships the same scripts from toolkit/.
TOOLKIT_ARMS = ['d-toolkit', 'd2-toolkit', 'd3-toolkit']
# twins.py stays in toolkit/ but is not shipped: it missed the replay's recall bar (3 of 62).
SHIPPED = ['install.py', 'check.py', 'outline.py', 'finish.py', 'g4t_common.py']
VENDOR = ['vendor/pyflakes/' + n for n in ('__init__.py', 'api.py', 'checker.py', 'messages.py', 'reporter.py', 'LICENSE.txt')]

# Prompt rules from experiment 01's section 3; C's pinned issue is the only template variable allowed.
PROMPTS = {
    'b-pace': ['prompts/system.md'],
    'd-toolkit': ['sub_agents/coder.md', 'sub_agents/installer.md'],
    'd2-toolkit': ['sub_agents/coder.md', 'sub_agents/installer.md'],
    'd3-toolkit': ['sub_agents/coder.md', 'sub_agents/installer.md'],
}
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


def scripts_dir(arm: str) -> Path:
    return HERE / 'bundles' / arm / 'submission' / 'skills' / 'toolkit' / 'scripts'


def build() -> None:
    for arm in TOOLKIT_ARMS:
        scripts = scripts_dir(arm)
        shutil.rmtree(scripts, ignore_errors=True)
        for rel in SHIPPED + VENDOR:
            dest = scripts / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(TOOLKIT / rel, dest)


def check_copy() -> list[str]:
    errors = []
    for arm in TOOLKIT_ARMS:
        scripts = scripts_dir(arm)
        for rel in SHIPPED + VENDOR:
            if not (scripts / rel).is_file() or not filecmp.cmp(TOOLKIT / rel, scripts / rel, shallow=False):
                errors.append(f'{arm} skill copy of {rel} differs from toolkit/')
        extra = {p.relative_to(scripts).as_posix() for p in scripts.rglob('*') if p.is_file()} - set(SHIPPED + VENDOR)
        errors += [f'unexpected file in the {arm} skill: {e}' for e in sorted(extra)]
    return errors


def check_prompts() -> list[str]:
    errors = []
    for arm, files in PROMPTS.items():
        for rel in files:
            path = HERE / 'bundles' / arm / 'submission' / rel
            if not path.is_file():
                continue
            text = path.read_text(encoding='utf-8')
            allowed = text.replace('{problem_description}', '')
            for ch, what in (('{', 'brace'), ('}', 'brace'), ('[', 'bracket'), (']', 'bracket'),
                             ('"', 'double quote'), ('`', 'backtick')):
                if ch in allowed:
                    errors.append(f'{arm}/{rel}: contains a {what}')
            if re.search(r'\bnever\b', text, flags=re.I):
                errors.append(f'{arm}/{rel}: uses "never"')
            if len(text) > BUDGET_FIT_CHARS:
                errors.append(f'{arm}/{rel}: {len(text)} characters, over Budget-Fit\'s {BUDGET_FIT_CHARS}')
            print(f'  {arm}/{rel}: {len(text)} characters')
    return errors


def main() -> int:
    if '--check' not in sys.argv:
        build()
    errors = check_copy() + check_prompts()
    for arm_dir in sorted((HERE / 'bundles').iterdir()):
        sub = arm_dir / 'submission'
        if sub.is_dir():
            print(f'{arm_dir.name}: {bundle_sha256(sub)}')
    for e in errors:
        print('ERROR', e)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
