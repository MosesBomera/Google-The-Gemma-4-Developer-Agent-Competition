"""Shared helpers for the experiment 02 toolkit (check, twins, outline, finish).

Standard library only. Every script runs inside the task sandbox, from the
repository root, with the sandbox's own python3.
"""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
from pathlib import Path

MAX_OUTPUT = 2000

# Files the grader strips from the patch (HARNESS_README section 8).
PROTECTED_NAMES = {
    'conftest.py', 'pytest.ini', '.pytest.ini', 'pyproject.toml', 'tox.ini', 'setup.cfg',
    'sitecustomize.py', 'usercustomize.py', '_swegemma_stubs.py',
}
TEST_DIRS = {'tests', 'test', 'testing'}
SKIP_DIRS = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', 'build', 'dist', '.tox', '.mypy_cache'}


def find_root() -> Path:
    """The git repository the agent works in."""
    for cand in (os.environ.get('PWD'), os.getcwd(), '/workspace'):
        if not cand:
            continue
        try:
            out = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=cand,
                                 capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.SubprocessError):
            continue
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    sys.exit('TOOLKIT ERROR: no git repository found; run this from /workspace')


def git(root: Path, *args: str, timeout: int = 30) -> str:
    out = subprocess.run(['git', *args], cwd=root, capture_output=True, text=True, timeout=timeout)
    return out.stdout


def is_test_path(rel: str) -> bool:
    parts = Path(rel).parts
    name = parts[-1]
    return (
        any(p in TEST_DIRS for p in parts[:-1])
        or name.startswith('test_')
        or name.endswith('_test.py')
        or name in PROTECTED_NAMES
    )


def changed_source_files(root: Path) -> list[str]:
    """Changed or new .py files that the grader keeps (not tests, not config)."""
    tracked = git(root, 'diff', '--name-only', 'HEAD').split()
    untracked = git(root, 'ls-files', '--others', '--exclude-standard').split()
    files = []
    for rel in dict.fromkeys(tracked + untracked):
        if rel.endswith('.py') and not is_test_path(rel) and (root / rel).is_file():
            files.append(rel)
    return files


def head_source(root: Path, rel: str) -> str | None:
    """The file as it was at the baseline commit, or None if it is new."""
    out = subprocess.run(['git', 'show', f'HEAD:{rel}'], cwd=root, capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


def changed_lines(root: Path, rel: str) -> set[int]:
    """Line numbers in the working-tree file that the diff adds or changes."""
    diff = git(root, 'diff', '-U0', 'HEAD', '--', rel)
    if not diff and head_source(root, rel) is None:
        text = (root / rel).read_text(encoding='utf-8', errors='replace')
        return set(range(1, text.count('\n') + 2))
    lines: set[int] = set()
    for m in re.finditer(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@', diff, flags=re.M):
        start, count = int(m.group(1)), int(m.group(2) or 1)
        lines.update(range(start, start + max(count, 1)))
    return lines


def iter_defs(tree: ast.AST, prefix: str = ''):
    """Yield (qualified name, node) for every function and class, nested ones included."""
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            qual = f'{prefix}{node.name}'
            yield qual, node
            yield from iter_defs(node, qual + '.')


def changed_defs(root: Path, rel: str) -> list[tuple[str, ast.AST]]:
    """The innermost functions or classes whose lines the diff touches."""
    try:
        tree = ast.parse((root / rel).read_text(encoding='utf-8', errors='replace'))
    except SyntaxError:
        return []
    touched = changed_lines(root, rel)
    hits = []
    for qual, node in iter_defs(tree):
        span = set(range(node.lineno, (node.end_lineno or node.lineno) + 1))
        if span & touched:
            hits.append((qual, node))
    # Keep the innermost: drop a class when one of its methods is listed.
    quals = {q for q, _ in hits}
    return [(q, n) for q, n in hits if not any(o != q and o.startswith(q + '.') for o in quals)]


def source_files(root: Path, include_tests: bool = False) -> list[str]:
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.'))
        for name in sorted(filenames):
            if name.endswith('.py'):
                rel = str((Path(dirpath) / name).relative_to(root))
                if include_tests or not is_test_path(rel):
                    files.append(rel)
    return files


def module_name(root: Path, rel: str) -> str | None:
    """Dotted module name for a file inside a package (also under src/), else None.

    Loose scripts such as setup.py or scripts/*.py return None, so nothing imports them.
    """
    path = Path(rel)
    parent = path.parent
    if parent == Path('.') or not (root / parent / '__init__.py').is_file():
        return None
    parts = [] if path.stem == '__init__' else [path.stem]
    while parent != Path('.') and (root / parent / '__init__.py').is_file():
        parts.insert(0, parent.name)
        parent = parent.parent
    return '.'.join(parts) or None


def emit(lines: list[str], verdict: str) -> None:
    """Print at most MAX_OUTPUT characters, always keeping the verdict as the last line."""
    body = '\n'.join(lines)
    room = MAX_OUTPUT - len(verdict) - 20
    if len(body) > room:
        body = body[:room].rsplit('\n', 1)[0] + '\n... (cut)'
    print((body + '\n' if body else '') + verdict)
