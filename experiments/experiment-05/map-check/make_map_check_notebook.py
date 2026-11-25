"""Write variants.json and the CPU notebook that runs map_check.py on OOD-45 (report section 3F).

    python3 map-check/make_map_check_notebook.py     (run from experiments/experiment-05/)

The F4 and F5 map commands are taken byte for byte from the bundles' prompts. The other variants change
only F4's source section, so any difference between them is that section's doing:
- f6-exclude: F5's folder exclusion without F5's 3-lines-per-file cap;
- rank: no folder names. The four non-test files with the most hits (the ranking the files-by-hits section
  already computes), up to 3 lines from each;
- rank-exclude: rank with F5's folder exclusion.
Every variant keeps the prompt rules (no braces, brackets, double quotes or backticks).
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
F4_SOURCE = "grep -rInE $P --include='*.py' . | grep -vE '(^|/)tests?/' | cut -c1-140 | head -12;"
EXCLUDE = "^(./)?(tests?|benchmarks|examples|docs|docs_src|scripts)/|/tests?/"
NEW_SOURCE = {
    'f6-exclude': f"grep -rInE $P --include='*.py' . | grep -vE '{EXCLUDE}' | cut -c1-140 | head -12;",
    'rank': ("grep -rIcE $P --include='*.py' . | grep -v ':0$' | grep -vE '(^|/)tests?/|(^|/)test_' | sort -t: -k2 -nr "
             "| head -4 | cut -d: -f1 | while read f; do grep -nE $P $f | head -3 | sed 's|^|'$f':|'; done "
             "| cut -c1-140 | head -12;"),
    'rank-exclude': (f"grep -rIcE $P --include='*.py' . | grep -v ':0$' | grep -vE '{EXCLUDE}|(^|/)test_' "
                     "| sort -t: -k2 -nr | head -4 | cut -d: -f1 | while read f; do grep -nE $P $f | head -3 "
                     "| sed 's|^|'$f':|'; done | cut -c1-140 | head -12;"),
}


def map_command(arm: str) -> str:
    text = (EXP / 'bundles' / arm / 'submission' / 'prompts' / 'system.md').read_text()
    return re.search(r'one run_command with the command (cd /workspace .*?)\n', text).group(1)


def md(text: str) -> dict:
    return {'cell_type': 'markdown', 'metadata': {}, 'source': text.strip('\n').splitlines(keepends=True)}


def code(text: str) -> dict:
    return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [],
            'source': text.strip('\n').splitlines(keepends=True)}


def main() -> None:
    f4 = map_command('f4-tool-output')
    assert f4.count(F4_SOURCE) == 1
    variants = {'f4': f4, 'f5': map_command('f5-map-source'), 'f6': map_command('f6-rank'), 'f7': map_command('f7-rank-code')}
    for name, seg in NEW_SOURCE.items():
        assert not re.search(r'[{}\[\]"`]', seg), f'{name} breaks the prompt rules'
        variants[name] = f4.replace(F4_SOURCE, seg)
    assert variants['rank'] == variants['f6'], 'F6 bundle map differs from the rank variant'
    del variants['rank']
    vjson = json.dumps(variants, indent=1) + '\n'
    (HERE / 'variants.json').write_text(vjson)
    script = (HERE / 'map_check.py').read_text()
    sha = {n: hashlib.sha256(t.encode()).hexdigest() for n, t in (('map_check.py', script), ('variants.json', vjson))}
    cells = [
        md('''
# Experiment 05: map-command check on OOD-45 (CPU)

Runs the map commands of F4, F5, F6 and F7 (from their bundles) and three candidates that change only the source section, on the
45 OOD-45 repositories, with search terms picked from each statement by a fixed rule, and records whether the
files the gold patch changes show up. No model and no GPU. Written by `experiments/experiment-05/map-check/make_map_check_notebook.py`;
the two files below are copied byte for byte and checked by hash. Report section 3F.

**Settings:** accelerator None, internet off, input `rodrigospalma/ood45-bugfix-split`.
'''),
        code('%%writefile map_check.py\n' + script),
        code('%%writefile variants.json\n' + vjson),
        code(f'''
import hashlib, subprocess, sys
from pathlib import Path
EXPECTED = {sha!r}
for name, want in EXPECTED.items():
    got = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    assert got == want, f'{{name}} is {{got[:12]}}, expected {{want[:12]}}'
print('files match', {{k: v[:12] for k, v in EXPECTED.items()}})
OOD_DIR = next(Path('/kaggle/input').glob('**/tools/ood45_harness.py')).parents[1]
print('OOD-45 at', OOD_DIR)
subprocess.run([sys.executable, 'map_check.py', str(OOD_DIR), 'variants.json', '/kaggle/working/map-check'], check=True)
'''),
    ]
    nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                                       'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 5}
    (HERE / 'run-map-check-ood45.ipynb').write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n')
    meta = {'id': 'bomera/experiment-05-map-check-ood-45', 'title': 'Experiment 05 - Map check OOD-45',
            'code_file': 'run-map-check-ood45.ipynb', 'language': 'python', 'kernel_type': 'notebook',
            'is_private': True, 'enable_gpu': False, 'enable_tpu': False, 'enable_internet': False,
            'dataset_sources': ['rodrigospalma/ood45-bugfix-split'], 'competition_sources': [],
            'kernel_sources': [], 'model_sources': []}
    (HERE / 'kernel-metadata.json').write_text(json.dumps(meta, indent=2) + '\n')
    print('variants:', ', '.join(variants), '| hashes', {k: v[:12] for k, v in sha.items()})


if __name__ == '__main__':
    main()
