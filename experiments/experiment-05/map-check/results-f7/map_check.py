"""Run map-command variants on OOD-45's 45 repositories and score what each one shows (report section 3F).

    python3 map_check.py OOD_DIR VARIANTS_JSON OUT_DIR [TASK_ID ...]

OOD_DIR holds tasks.jsonl and snapshots/<id>.tgz. VARIANTS_JSON maps a variant name to the exact map command
from a prompt (with P='NAME1|NAME2|NAME3' and cd /workspace in it). For each task the script unpacks the snapshot,
picks search terms from the statement with a fixed rule (no model), runs every variant in bash with those terms,
and records where the files the gold patch changes show up. Nothing here runs the agent or a GPU.

Two term sets per statement, so a result doesn't hang on one way of choosing:
- first4: the first four identifier-like words of the statement that occur in the repository's Python files;
- rare4: the four of those that occur in the fewest files (the most specific).
Identifier-like: a word in backticks, or one with an underscore, an inner capital (camelCase) or a dot-joined
name. Words shorter than 3 characters and a short list of common words are dropped. Each statement is run
twice: g1, the rewritten report with fix material removed, and g2, the original PR or issue text.

near_fix: a source line in a gold file whose next 40 lines reach a gold hunk (old-side line numbers, as the
snapshot is the unfixed code). The map's next step reads with grep -n -A 40, so that is what the model would see.
import_lines_in_source: shown lines that are imports or a name in a multi-line import list.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

COMMON = set('''self None True False return import from class def with assert print raise error Error value values
type types list dict str int float bool object data file files path name names test tests example examples the and
for not this that when then else elif None args kwargs param params result results default config option options
python pytest version README http https'''.split())

TEST_PATH = re.compile(r'(^|/)(tests?|testing|testsuite)/|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$')
JUNK_PATH = re.compile(r'^(\./)?(benchmarks?|examples?|docs?|docs_src|scripts|demos?|tutorials?|samples?|tools|site|assets)/')


IDENT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')


def identifier_like(w: str) -> bool:
    """A name a person would grep for: snake_case, camelCase or CapWords with an inner capital, CONSTANT_CASE."""
    return ('_' in w.strip('_') or w.startswith('__') or bool(re.search(r'[a-z][A-Z]|[A-Z]{2,}[a-z]', w))
            or (w.isupper() and len(w) >= 4))


def candidates(text: str) -> list[str]:
    # Inline backticks holding exactly one (dotted) name count whatever its shape; fenced code blocks don't,
    # since every word of the reproduction would qualify.
    inline = set()
    for seg in re.findall(r'(?<!`)`([^`\n]+)`(?!`)', text):
        if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.]*(\(\))?', seg.strip()):
            inline.update(seg.strip().rstrip('()').split('.'))
    out = []
    for m in re.finditer(r'[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*', text):
        parts = m.group(0).split('.')
        for w in parts:
            if len(w) < 3 or w in COMMON or w in out:
                continue
            if w in inline or identifier_like(w) or (len(parts) > 1 and len(w) >= 4):
                out.append(w)
    return out


def file_hits(repo: Path, word: str) -> int:
    r = subprocess.run(['grep', '-rlwF', '--include=*.py', word, '.'], cwd=repo, capture_output=True, text=True)
    return len(r.stdout.splitlines())


def term_sets(repo: Path, text: str) -> dict[str, list[str]]:
    present = []
    for w in candidates(text):
        n = file_hits(repo, w)
        if n:
            present.append((w, n))
        if len(present) >= 25:
            break
    first4 = [w for w, _ in present[:4]]
    rare4 = [w for w, _ in sorted(present, key=lambda x: x[1])[:4]]
    return {'first4': first4, 'rare4': rare4}


def sections(out: str) -> dict[str, list[str]]:
    secs, cur = {}, None
    for line in out.splitlines():
        if line.startswith('## '):
            cur = line[3:].split(':')[0].strip()
            secs[cur] = []
        elif cur is not None:
            secs[cur].append(line)
    return secs


def norm(path: str) -> str:
    return path[2:] if path.startswith('./') else path


IMPORT_CODE = re.compile(r'\s*(from\s+\S+\s+)?import\s|\s+[\w.]+(\s+as\s+\w+)?,?\s*$')


def hunks(patch: str) -> dict[str, list[tuple[int, int]]]:
    out, cur = {}, None
    for line in patch.splitlines():
        m = re.match(r'diff --git a/(\S+)', line)
        if m:
            cur = m.group(1)
            out[cur] = []
        m = re.match(r'@@ -(\d+)(?:,(\d+))? ', line)
        if m and cur:
            a, b = int(m.group(1)), int(m.group(2) or 1)
            out[cur].append((a, a + max(b, 1) - 1))
    return out


def near_hunk(path: str, line: int, gold_hunks: dict) -> bool:
    return any(line <= end and line + 40 >= start for start, end in gold_hunks.get(path, []))


def score(secs: dict[str, list[str]], gold: list[str], gold_tests: list[str], gold_hunks: dict | None = None) -> dict:
    gold_hunks = gold_hunks or {}
    src = [l for l in secs.get('source', []) if l.strip()]
    paths = [norm(l.split(':', 1)[0]) for l in src]
    parts = [l.split(':', 2) for l in src]
    nums = [int(x[1]) if len(x) == 3 and x[1].isdigit() else 0 for x in parts]
    codes = [x[2] if len(x) == 3 else '' for x in parts]
    near_idx = [i for i, (p, n) in enumerate(zip(paths, nums)) if n and near_hunk(p, n, gold_hunks)]
    first_gold = next((i + 1 for i, p in enumerate(paths) if p in gold), None)
    fbh = [norm(l.split(':', 1)[0]) for l in secs.get('files by hits', []) if l.strip()]
    near = secs.get('nearest test', [])
    near_file = norm(near[0].split(' line ')[0]) if near and ' line ' in near[0] else ''
    tests = [l for l in secs.get('tests', []) if l.strip()]
    return {
        'src_lines': len(src),
        'src_files': len(set(paths)),
        'gold_in_source': int(first_gold is not None),
        'first_gold_line': first_gold or '',
        'test_lines_in_source': sum(bool(TEST_PATH.search(p)) for p in paths),
        'junk_lines_in_source': sum(bool(JUNK_PATH.match(p)) for p in paths),
        'gold_lines_in_source': sum(p in gold for p in paths),
        'near_fix': int(bool(near_idx)),
        'first_near_fix_line': near_idx[0] + 1 if near_idx else '',
        'near_fix_lines': len(near_idx),
        'import_lines_in_source': sum(bool(IMPORT_CODE.match(c)) for c in codes),
        'gold_in_files_by_hits': int(any(p in gold for p in fbh)),
        'tests_lines': len(tests),
        'gold_test_in_tests': int(any(norm(l.split(':', 1)[0]) in gold_tests for l in tests)),
        'nearest_is_gold_test': int(near_file in gold_tests),
    }


def unpack(tgz: Path, dest: Path) -> Path:
    with tarfile.open(tgz) as tf:
        tf.extractall(dest, filter='fully_trusted')
    kids = [p for p in dest.iterdir() if not p.name.startswith('.')]
    return kids[0] if len(kids) == 1 and kids[0].is_dir() and not (dest / '.git').exists() else dest


def main() -> int:
    ood_dir, variants_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    only = set(sys.argv[4:])
    variants = json.loads(variants_path.read_text())
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, raw = [], {}
    tasks = [json.loads(l) for l in open(ood_dir / 'tasks.jsonl')]
    for t in tasks:
        tid = t['instance_id']
        if only and tid not in only:
            continue
        gold = re.findall(r'^diff --git a/(\S+)', t['patch'], re.M)
        gold_tests = re.findall(r'^diff --git a/(\S+)', t['test_patch'], re.M)
        gold_hunks = hunks(t['patch'])
        work = Path(tempfile.mkdtemp(prefix='map_'))
        try:
            repo = unpack(ood_dir / 'snapshots' / f'{tid}.tgz', work)
            for stmt_name, text in (('g1', t['problem_statement']), ('g2', t['problem_statement_original'])):
                for set_name, terms in term_sets(repo, text or '').items():
                    if not terms:
                        rows.append({'task': tid, 'statement': stmt_name, 'terms': set_name, 'P': '', 'variant': '-'})
                        continue
                    P = '|'.join(terms)
                    for vname, cmd in variants.items():
                        c = cmd.replace("P='NAME1|NAME2|NAME3'", f"P='{P}'").replace('cd /workspace', f'cd {repo}', 1)
                        r = subprocess.run(['bash', '-c', c], capture_output=True, text=True, timeout=300)
                        secs = sections(r.stdout)
                        rows.append({'task': tid, 'repo': t['repo'], 'statement': stmt_name, 'terms': set_name, 'P': P,
                                     'variant': vname, 'exit': r.returncode, 'stderr_lines': len(r.stderr.splitlines()),
                                     **score(secs, gold, gold_tests, gold_hunks)})
                        raw[f'{tid}|{stmt_name}|{set_name}|{vname}'] = r.stdout[-6000:]
            print(tid, 'done', flush=True)
        except Exception as e:  # one broken snapshot shouldn't lose the rest
            print(tid, 'FAILED', repr(e), flush=True)
            rows.append({'task': tid, 'variant': 'ERROR', 'P': repr(e)[:200]})
        finally:
            shutil.rmtree(work, ignore_errors=True)
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(out_dir / 'map_check.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    (out_dir / 'map_outputs.json').write_text(json.dumps(raw, indent=0))
    summarize(rows, variants)
    return 0


def summarize(rows: list[dict], variants: dict) -> None:
    ok = [r for r in rows if r.get('variant') in variants]
    runs = sorted({(r['task'], r['statement'], r['terms']) for r in ok})
    print(f'\n{len(runs)} task x statement x term-set runs, {len({r[0] for r in runs})} tasks')
    cols = ['gold_in_source', 'near_fix', 'near_fix_lines', 'gold_lines_in_source', 'import_lines_in_source', 'gold_in_files_by_hits', 'src_lines', 'src_files', 'test_lines_in_source',
            'junk_lines_in_source', 'nearest_is_gold_test', 'gold_test_in_tests', 'stderr_lines']
    for stmt in ('g1', 'g2', 'all'):
        print(f'\n== statement {stmt} (sums over runs; gold_in_source is runs where a gold file shows)')
        print('variant'.ljust(14) + ''.join(c[:14].rjust(15) for c in cols))
        for v in variants:
            sel = [r for r in ok if r['variant'] == v and (stmt == 'all' or r['statement'] == stmt)]
            print(v.ljust(14) + ''.join(str(sum(int(r[c] or 0) for r in sel)).rjust(15) for c in cols))
    print('\ntasks (of', len({r[0] for r in runs}), ') with near_fix in at least one run:')
    for v in variants:
        print(' ', v.ljust(12), len({r['task'] for r in ok if r['variant'] == v and int(r.get('near_fix') or 0)}))


if __name__ == '__main__':
    sys.exit(main())
