"""outline.py PATH [SYMBOL]: find your way around a long file.

With a path only, it lists the file's classes and functions with their line ranges.
With a symbol as well (a name such as APIRoute or APIRoute.__init__), it prints that
definition's source with line numbers, up to 150 lines.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from g4t_common import emit, find_root, iter_defs  # noqa: E402

MAX_SYMBOL_LINES = 150


def main(argv: list[str]) -> None:
    if not argv:
        emit([], 'OUTLINE: give a file path, and optionally a symbol name')
        return
    root = find_root()
    path = Path(argv[0])
    if not path.is_absolute():
        path = root / path
    if not path.is_file():
        emit([], f'OUTLINE: no such file {argv[0]}')
        return
    src = path.read_text(encoding='utf-8', errors='replace')
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        emit([], f'OUTLINE: {argv[0]} does not parse (line {exc.lineno}: {exc.msg})')
        return
    defs = list(iter_defs(tree))
    total_lines = src.count('\n') + 1

    if len(argv) > 1:
        want = argv[1]
        hits = [(q, n) for q, n in defs if q == want] or [(q, n) for q, n in defs if q.split('.')[-1] == want.split('.')[-1]]
        if not hits:
            emit([], f'OUTLINE: no definition named {want} in {argv[0]}')
            return
        lines = src.splitlines()
        out = []
        for q, n in hits[:3]:
            start = min([d.lineno for d in getattr(n, 'decorator_list', [])] + [n.lineno])
            end = min(n.end_lineno or n.lineno, start + MAX_SYMBOL_LINES - 1)
            out.append(f'{q}, lines {start}-{n.end_lineno}:')
            out.extend(f'{i:5d}  {lines[i - 1]}' for i in range(start, end + 1))
            if end < (n.end_lineno or end):
                out.append(f'... cut at {MAX_SYMBOL_LINES} lines; read the rest with read_file')
        # Symbol bodies can be long; allow more than the usual 2,000 characters.
        print('\n'.join(out)[:9000])
        return

    out = []
    for q, n in defs:
        depth = q.count('.')
        kind = 'class' if isinstance(n, ast.ClassDef) else 'async def' if isinstance(n, ast.AsyncFunctionDef) else 'def'
        if depth > 1:
            continue   # functions nested inside methods add little
        out.append(f'{"    " * depth}{kind} {q.split(".")[-1]}  {n.lineno}-{n.end_lineno}')
    emit(out, f'OUTLINE: {argv[0]}, {total_lines} lines, {len(out)} definitions')


if __name__ == '__main__':
    main(sys.argv[1:])
