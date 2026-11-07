"""twins.py: places that may need the same change as the one already made.

Run from the repository root after the first edit. For every function or class the
diff touches, it lists:

- same-name and paired-name definitions elsewhere (foo/afoo, foo/async_foo, foo_async,
  sync/async methods of the same name in other classes or modules);
- definitions whose code is similar to the original;
- call sites, when the edit changed the signature;
- parallel files (v1/v2, a-prefixed or async-named modules with the same role);
- files that most often changed together with the edited file in the git history.

The last line is TWINS: <n> places to review, or TWINS: none found.
"""

from __future__ import annotations

import ast
import io
import re
import sys
import tokenize
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from g4t_common import (  # noqa: E402
    changed_defs, changed_source_files, emit, find_root, git, head_source, is_test_path,
    iter_defs, source_files,
)

SIMILARITY = 0.45
MAX_PER_KIND = 6


def name_variants(name: str) -> set[str]:
    base = name
    for pre in ('async_', 'sync_', 'a'):
        if name.startswith(pre) and len(name) > len(pre) + 2:
            base = name[len(pre):]
            break
    for suf in ('_async', '_sync'):
        if name.endswith(suf):
            base = name[: -len(suf)]
    out = {base, f'a{base}', f'async_{base}', f'{base}_async', f'sync_{base}', f'{base}_sync'}
    out |= {re.sub(r'\d+', lambda m: str(int(m.group()) + d), base) for d in (-1, 1) if re.search(r'\d', base)}
    return out


def shingles(src: str, n: int = 4) -> set[tuple[str, ...]]:
    toks = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type in (tokenize.NAME, tokenize.OP, tokenize.NUMBER, tokenize.STRING):
                toks.append(tok.string if tok.type != tokenize.STRING else 'S')
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return {tuple(toks[i:i + n]) for i in range(max(0, len(toks) - n + 1))}


def body_source(src: str, node: ast.AST) -> str:
    lines = src.splitlines()
    start = (node.body[0].lineno if getattr(node, 'body', None) else node.lineno) - 1
    return '\n'.join(lines[start:node.end_lineno])


def build_index(root: Path):
    index = []   # (rel, qual, node, src)
    for rel in source_files(root):
        try:
            src = (root / rel).read_text(encoding='utf-8', errors='replace')
            tree = ast.parse(src)
        except (OSError, SyntaxError, ValueError):
            continue
        for qual, node in iter_defs(tree):
            index.append((rel, qual, node, src))
    return index


def signature(node: ast.AST) -> str:
    return ast.dump(node.args) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else ''


def find_old(root: Path, rel: str, qual: str):
    old_src = head_source(root, rel)
    if old_src is None:
        return None, None
    try:
        for q, node in iter_defs(ast.parse(old_src)):
            if q == qual:
                return node, old_src
    except SyntaxError:
        pass
    return None, old_src


def co_changed(root: Path, rel: str) -> list[tuple[str, int, int]]:
    log = git(root, 'log', '--name-only', '--format=--%H', '-n', '200', '--', rel, timeout=60)
    commits = [c for c in log.split('--') if c.strip()]
    if len(commits) < 3:
        return []
    counts = Counter()
    for commit in commits:
        files = set(commit.split()[1:])
        for f in files:
            if f != rel and f.endswith('.py') and not is_test_path(f):
                counts[f] += 1
    return [(f, c, len(commits)) for f, c in counts.most_common(3) if c >= 2 and (root / f).is_file()]


def main() -> None:
    root = find_root()
    changed = changed_source_files(root)
    if not changed:
        emit([], 'TWINS: no source file has changed yet')
        return
    index = build_index(root)
    edited = {(rel, q) for rel in changed for q, _ in changed_defs(root, rel)}
    lines, total = [], 0
    seen: set[tuple[str, str]] = set()
    shingle_cache: dict[tuple[str, str], set] = {}

    for rel in changed:
        defs = changed_defs(root, rel)
        for qual, node in defs:
            short = qual.split('.')[-1]
            dunder = short.startswith('__') and short.endswith('__')
            old_node, old_src = find_old(root, rel, qual)
            entries = []

            if not dunder:
                variants = name_variants(short)
                same = [(r, q, n) for r, q, n, _s in index
                        if q.split('.')[-1] in variants and (r, q) != (rel, qual)]
                for r, q, n in same[:MAX_PER_KIND]:
                    tag = ' (already edited)' if (r, q) in edited else ''
                    entries.append(f'  same or paired name: {r}:{n.lineno} {q}{tag}')
                    seen.add((r, q))
                if len(same) > MAX_PER_KIND:
                    entries.append(f'  ... and {len(same) - MAX_PER_KIND} more with that name')

            ref_node, ref_src = (old_node, old_src) if old_node is not None else (node, (root / rel).read_text(encoding='utf-8', errors='replace'))
            ref = shingles(body_source(ref_src, ref_node))
            if len(ref) >= 15 and isinstance(ref_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                sims = []
                for r, q, n, s in index:
                    if (r, q) in seen or (r, q) == (rel, qual) or not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    if (r, q) not in shingle_cache:
                        shingle_cache[(r, q)] = shingles(body_source(s, n))
                    other = shingle_cache[(r, q)]
                    if len(other) < 10:
                        continue
                    score = len(ref & other) / len(ref | other)
                    if score >= SIMILARITY:
                        sims.append((score, r, q, n))
                for score, r, q, n in sorted(sims, reverse=True)[:MAX_PER_KIND]:
                    tag = ' (already edited)' if (r, q) in edited else ''
                    entries.append(f'  similar code ({score:.0%}): {r}:{n.lineno} {q}{tag}')
                    seen.add((r, q))

            if old_node is not None and signature(old_node) != signature(node) and not dunder:
                calls = []
                for r, q, n, _s in index:
                    for sub in ast.walk(n):
                        if isinstance(sub, ast.Call):
                            f = sub.func
                            called = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
                            if called == short:
                                calls.append(f'{r}:{sub.lineno}')
                calls = list(dict.fromkeys(calls))
                if calls:
                    entries.append(f'  signature changed; calls to {short}: ' + ', '.join(calls[:10])
                                   + (f' and {len(calls) - 10} more' if len(calls) > 10 else ''))

            if entries:
                lines.append(f'{rel} {qual}:')
                lines.extend(entries)
                total += sum(1 for e in entries if not e.endswith('(already edited)'))

        # Definitions the edit removed or renamed: every remaining call to the old name breaks.
        old_src = head_source(root, rel)
        if old_src is not None:
            try:
                old_quals = {q for q, _ in iter_defs(ast.parse(old_src))}
                new_quals = {q for q, _ in iter_defs(ast.parse((root / rel).read_text(encoding='utf-8', errors='replace')))}
            except SyntaxError:
                old_quals = new_quals = set()
            for gone in sorted(old_quals - new_quals):
                short = gone.split('.')[-1]
                if short.startswith('__') or any(q.split('.')[-1] == short for q in new_quals):
                    continue
                calls = []
                for r, q, n, _s in index:
                    for sub in ast.walk(n):
                        if isinstance(sub, ast.Call):
                            f = sub.func
                            called = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
                            if called == short:
                                calls.append(f'{r}:{sub.lineno}')
                calls = list(dict.fromkeys(calls))
                if calls:
                    lines.append(f'{rel}: {gone} was removed or renamed; calls to {short} remain: ' + ', '.join(calls[:10])
                                 + (f' and {len(calls) - 10} more' if len(calls) > 10 else ''))
                    total += 1

        # Parallel files
        path = Path(rel)
        variants = name_variants(path.stem)
        parallel = [f for f in source_files(root)
                    if f != rel and f not in changed and (Path(f).stem in variants or
                    (Path(f).name == path.name and Path(f).parent != path.parent and path.stem != '__init__'))]
        for f in parallel[:MAX_PER_KIND]:
            lines.append(f'{rel}: parallel file {f}')
            total += 1
        for f, c, n in co_changed(root, rel):
            if f not in changed:
                lines.append(f'{rel}: changed together with {f} in {c} of {n} commits')
                total += 1

    emit(lines, f'TWINS: {total} places to review' if total else 'TWINS: none found')


if __name__ == '__main__':
    main()
