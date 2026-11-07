"""Offline tests for the experiment 02 toolkit (plan task 2.3).

Each test builds a small git repository, makes an edit the way the agent would, and
runs a script as the agent does: a subprocess started from the repository root.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path


TOOLKIT = Path(__file__).resolve().parents[1]


def sh(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def make_repo(tmp_path: Path, files: dict[str, str]) -> Path:
    repo = tmp_path / 'workspace'
    repo.mkdir()
    for rel, text in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text).lstrip())
    sh(repo, 'git', 'init', '-q')
    sh(repo, 'git', 'config', 'user.email', 't@t')
    sh(repo, 'git', 'config', 'user.name', 't')
    sh(repo, 'git', 'add', '-A')
    sh(repo, 'git', 'commit', '-q', '-m', 'baseline')
    return repo


def run_tool(repo: Path, script: str, *args: str, **extra_env: str) -> str:
    env = dict(os.environ, PWD=str(repo), **extra_env)
    res = subprocess.run([sys.executable, str(TOOLKIT / script), *args], cwd=repo, env=env,
                         capture_output=True, text=True, timeout=300)
    out = res.stdout + res.stderr
    assert len(res.stdout) <= 2000 or script == 'outline.py', f'{script} printed {len(res.stdout)} characters'
    return out


def last_line(out: str) -> str:
    return out.strip().splitlines()[-1]


PKG = {
    'pkg/__init__.py': 'from pkg.core import add, aadd\n',
    'pkg/core.py': '''
        def add(a, b):
            total = a + b
            if total < 0:
                total = 0
            return total


        async def aadd(a, b):
            total = a + b
            if total < 0:
                total = 0
            return total


        def use():
            return add(1, 2)
        ''',
    'tests/test_core.py': '''
        from pkg.core import add

        def test_add():
            assert add(1, 2) == 3

        def test_negative():
            assert add(-5, 1) == 0
        ''',
}


# ---------------------------------------------------------------- check.py

def test_check_pass_on_good_edit(tmp_path):
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('total = a + b\n    if', 'total = b + a\n    if', 1))
    out = run_tool(repo, 'check.py')
    assert last_line(out) == 'CHECK PASS', out
    assert 'tests/test_core.py' in out


def test_check_syntax_error(tmp_path):
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('return add(1, 2)', 'return add(1, 2'))
    out = run_tool(repo, 'check.py')
    assert last_line(out).startswith('CHECK FAIL: syntax error in pkg/core.py'), out


def test_check_new_undefined_name(tmp_path):
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('return add(1, 2)', 'return add(1, HTTP_401_UNAUTHORIZED)'))
    out = run_tool(repo, 'check.py')
    assert 'CHECK FAIL' in last_line(out) and 'HTTP_401_UNAUTHORIZED' in last_line(out), out


def test_check_broken_import(tmp_path):
    repo = make_repo(tmp_path, PKG)
    init = repo / 'pkg/__init__.py'
    init.write_text('from pkg.core import add, aadd\nfrom pkg.missing import thing\n')
    out = run_tool(repo, 'check.py')
    assert 'import pkg fails' in last_line(out), out


def test_check_new_test_failure(tmp_path):
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('total = a + b\n    if', 'total = a - b\n    if', 1))
    out = run_tool(repo, 'check.py')
    assert 'NEW FAILURE: tests/test_core.py::test_add' in out, out
    assert last_line(out).startswith('CHECK FAIL: 1 test(s) fail'), out
    # The edit is back in place after the baseline run.
    assert 'a - b' in core.read_text()
    assert not (repo / '.git' / 'g4t-backup').exists()


def test_check_new_failure_with_forced_colour(tmp_path):
    # Jupyter and some CI shells force coloured pytest output; it must not hide a failure.
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('total = a + b\n    if', 'total = a - b\n    if', 1))
    out = run_tool(repo, 'check.py', FORCE_COLOR='1', PY_COLORS='1')
    assert 'NEW FAILURE: tests/test_core.py::test_add' in out, out
    assert last_line(out).startswith('CHECK FAIL'), out


def test_check_already_failing_test(tmp_path):
    files = dict(PKG)
    files['tests/test_core.py'] = PKG['tests/test_core.py'] + '''
        def test_broken_before():
            assert add(2, 2) == 5
        '''
    repo = make_repo(tmp_path, files)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('total = a + b\n    if', 'total = b + a\n    if', 1))
    out = run_tool(repo, 'check.py')
    assert 'ALREADY FAILING: tests/test_core.py::test_broken_before' in out, out
    assert last_line(out).startswith('CHECK PASS'), out


def test_check_restores_interrupted_backup(tmp_path):
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    edited = core.read_text().replace('return add(1, 2)', 'return add(2, 1)')
    # Simulate a run that died with the baseline swapped in.
    backup = repo / '.git' / 'g4t-backup' / 'pkg'
    backup.mkdir(parents=True)
    (backup / 'core.py').write_text(edited)
    (repo / '.git' / 'g4t-backup' / 'manifest.json').write_text('["pkg/core.py"]')
    out = run_tool(repo, 'check.py')
    assert 'Restored your edits' in out
    assert core.read_text() == edited


def test_check_no_change(tmp_path):
    repo = make_repo(tmp_path, PKG)
    assert last_line(run_tool(repo, 'check.py')) == 'CHECK FAIL: no source file has changed yet'


# ---------------------------------------------------------------- twins.py

def test_twins_async_twin_and_similar(tmp_path):
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('total = 0\n    return total', 'total = None\n    return total', 1))
    out = run_tool(repo, 'twins.py')
    assert 'pkg/core.py:' in out and 'aadd' in out, out
    assert last_line(out).startswith('TWINS: '), out


def test_twins_signature_callers(tmp_path):
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('def add(a, b):', 'def add(a, b, clamp=True):'))
    out = run_tool(repo, 'twins.py')
    assert 'signature changed; calls to add: pkg/core.py:' in out, out


def test_twins_renamed_function_callers(tmp_path):
    files = {
        'pkg/__init__.py': '',
        'pkg/parsers.py': 'class Parser:\n    def complete(self):\n        return True\n',
        'pkg/pool.py': 'from pkg.parsers import Parser\n\ndef close(p):\n    return p.complete()\n',
    }
    repo = make_repo(tmp_path, files)
    (repo / 'pkg/parsers.py').write_text('class Parser:\n    def reset(self):\n        return True\n')
    out = run_tool(repo, 'twins.py')
    assert 'Parser.complete was removed or renamed; calls to complete remain: pkg/pool.py:4' in out, out


def test_twins_parallel_v1_v2(tmp_path):
    files = {
        'pkg/__init__.py': '',
        'pkg/_compat/__init__.py': '',
        'pkg/_compat/v1.py': 'def create_model(x):\n    return x + 1\n',
        'pkg/_compat/v2.py': 'def create_model(x):\n    return x + 2\n',
    }
    repo = make_repo(tmp_path, files)
    (repo / 'pkg/_compat/v1.py').write_text('def create_model(x):\n    return x + 10\n')
    out = run_tool(repo, 'twins.py')
    assert 'pkg/_compat/v2.py' in out, out


def test_twins_no_change(tmp_path):
    repo = make_repo(tmp_path, PKG)
    assert last_line(run_tool(repo, 'twins.py')) == 'TWINS: no source file has changed yet'


# ---------------------------------------------------------------- finish.py

def test_finish_removes_scratch_keeps_new_module(tmp_path):
    repo = make_repo(tmp_path, PKG)
    (repo / 'repro.py').write_text('print(1)\n')
    (repo / 'out.txt').write_text('x\n')
    (repo / 'pkg' / 'sse.py').write_text('class EventSourceResponse:\n    pass\n')
    (repo / 'scripts').mkdir()
    (repo / 'scripts' / 'prepare_release.py').write_text('print(1)\n')
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('return add(1, 2)', 'return add(2, 1)'))
    out = run_tool(repo, 'finish.py')
    assert not (repo / 'repro.py').exists() and not (repo / 'out.txt').exists()
    assert (repo / 'pkg' / 'sse.py').exists() and (repo / 'scripts' / 'prepare_release.py').exists()
    assert 'pkg/sse.py' in out and last_line(out) == 'FINISH: ready for submit_patch (compiles and imports)', out


def test_finish_reports_test_edits(tmp_path):
    repo = make_repo(tmp_path, PKG)
    (repo / 'tests/test_core.py').write_text('def test_x():\n    pass\n')
    out = run_tool(repo, 'finish.py')
    assert 'grader discards: tests/test_core.py' in out
    assert last_line(out) == 'FINISH: the patch has no source change yet'


def test_finish_catches_a_broken_package(tmp_path):
    # The coder skipped check.py: finish.py's quick checks still catch the broken import.
    repo = make_repo(tmp_path, PKG)
    core = repo / 'pkg/core.py'
    core.write_text(core.read_text().replace('return add(1, 2)', 'return add(1, 2) + missing_name'))
    out = run_tool(repo, 'finish.py')
    assert 'New undefined name' in out and last_line(out).startswith('FINISH: NOT READY, CHECK FAIL:'), out
    core.write_text(core.read_text().replace('def use():', 'def use(:'))
    out = run_tool(repo, 'finish.py')
    assert 'syntax error in pkg/core.py' in last_line(out), out


# ---------------------------------------------------------------- outline.py

def test_outline_list_and_symbol(tmp_path):
    repo = make_repo(tmp_path, PKG)
    out = run_tool(repo, 'outline.py', 'pkg/core.py')
    assert 'def add  1-5' in out and 'async def aadd' in out, out
    out = run_tool(repo, 'outline.py', 'pkg/core.py', 'use')
    assert 'use, lines 15-16:' in out and 'return add(1, 2)' in out, out


# ---------------------------------------------------------------- install.py

def test_install_twice_from_skill_layout(tmp_path):
    repo = make_repo(tmp_path, PKG)
    skill = tmp_path / 'td' / 'scripts'
    shutil.copytree(TOOLKIT, skill, ignore=shutil.ignore_patterns('tests', '__pycache__', 'replay.py', '*.pyc'))
    env = dict(os.environ, PWD=str(repo))
    for _ in range(2):
        res = subprocess.run([sys.executable, str(skill / 'install.py')], cwd=skill.parent, env=env,
                             capture_output=True, text=True, timeout=60)
        assert res.returncode == 0 and 'TOOLKIT READY' in res.stdout, res.stdout + res.stderr
    dest = repo / '.git' / 'g4t'
    for name in ('check.py', 'twins.py', 'outline.py', 'finish.py', 'g4t_common.py', 'vendor/pyflakes/checker.py'):
        assert (dest / name).is_file(), name
    # The installed copy works from the repository root, and git doesn't see it.
    assert subprocess.run(['git', 'status', '--porcelain'], cwd=repo, capture_output=True, text=True).stdout == ''
    res = subprocess.run([sys.executable, str(dest / 'outline.py'), 'pkg/core.py'], cwd=repo, env=env,
                         capture_output=True, text=True)
    assert 'def add' in res.stdout
