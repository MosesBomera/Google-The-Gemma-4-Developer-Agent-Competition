"""Write the submission notebook for Q1, the skill-script probe (report.md, section 4.4).

    python3 make_probe_submit_notebook.py     writes submit-q1-skill-probe.ipynb and kaggle/submit-q1-skill-probe/kernel-metadata.json

Ported from experiment 02's make_submit_notebook.py, which built D3's notebook. One change on purpose:
every file is written as human-readable text in its own %%writefile cell, exactly as it is in
bundles/q1-skill-probe/submission/. Nothing is base64 or otherwise encoded, so anyone can read every
line that goes into the zip. The last cell still refuses to finish unless the zip's SHA-256 is the
bundle's hash, so a changed character can't slip through.

The notebook needs only the standard library and PyYAML, no GPU and no datasets.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_bundles import bundle_sha256  # noqa: E402

ARM = 'q1-skill-probe'
CODER_NAME = 'swe_toolkit_coder'
SRC_DIR = '/tmp/submission'


def md(text: str) -> dict:
    return {'cell_type': 'markdown', 'metadata': {}, 'source': text.strip('\n').splitlines(keepends=True)}


def code(text: str) -> dict:
    return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [],
            'source': text.strip('\n').splitlines(keepends=True)}


def writefile_cell(rel: str, data: bytes) -> dict:
    """A %%writefile cell: the magic line, then the file's text exactly as it is."""
    text = data.decode('utf-8')
    assert text.endswith('\n') and not text.endswith('\n\n'), f'{rel}: must end with exactly one newline'
    assert '\r' not in text and '\t' not in text, f'{rel}: carriage returns or tabs would not survive as written'
    return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [],
            'source': f'%%writefile {SRC_DIR}/{rel}\n{text}'.splitlines(keepends=True)}


SETUP = '''
import hashlib
import shutil
import tempfile
import zipfile
from pathlib import Path

import yaml

SRC_DIR = Path('/tmp/submission')
if SRC_DIR.exists():
    shutil.rmtree(SRC_DIR)
for folder in FOLDERS:
    (SRC_DIR / folder).mkdir(parents=True, exist_ok=True)
print(f'Made {SRC_DIR} and {len(FOLDERS)} folders; the next cells write each file into them')
'''

VALIDATE = '''
EXPECTED_MODEL = 'gemma-4-31b-it-qat-w4a16-ct'
MAX_TOTAL_BYTES = 3 * 1024**3
ALLOWED_EXTENSIONS = {'.yaml', '.yml', '.md', '.txt', '.py', '.json', '.safetensors'}
HARNESS_TOOLS = {
    'run_command', 'submit_patch', 'get_status', 'read_file', 'edit_file', 'write_file',
    'get_code_neighbors', 'search_similar_code', 'get_code_subgraph',
}
WORKFLOW_CLASSES = {'SequentialAgent', 'LoopAgent', 'ParallelAgent'}
FORBIDDEN_GEN_FIELDS = {'tools', 'system_instruction', 'http_options', 'safety_settings', 'response_schema'}
BUDGET_KEYS = {'timeout_seconds', 'max_tool_calls', 'max_time_minutes', 'max_turns'}
WORKING_DIR = Path('/kaggle/working')
ZIP_PATH = WORKING_DIR / 'submission.zip'
FIXED_DATE = (1980, 1, 1, 0, 0, 0)


def load_yaml(path, root):
    """Load YAML, resolving !include relative to the including file and refusing paths outside root."""

    class Loader(yaml.SafeLoader):
        pass

    def include(loader, node):
        rel = loader.construct_scalar(node)
        assert not Path(rel).is_absolute() and '..' not in Path(rel).parts, f'Unsafe include {rel!r} in {path}'
        target = (path.parent / rel).resolve()
        assert target.is_relative_to(root.resolve()), f'Include {rel!r} leaves the submission'
        assert target.is_file(), f'Missing include {rel!r} in {path.relative_to(root)}'
        if target.suffix in ('.yaml', '.yml'):
            return load_yaml(target, root)
        return target.read_text(encoding='utf-8')

    Loader.add_constructor('!include', include)
    with path.open(encoding='utf-8') as f:
        return yaml.load(f, Loader=Loader)


def walk_agents(agent, path, root):
    """Yield (agent, file) for the agent and every sub-agent, following config_path entries."""
    yield agent, path
    for child in agent.get('sub_agents') or []:
        if isinstance(child, dict) and 'config_path' in child:
            rel = child['config_path']
            assert '..' not in Path(rel).parts, f'Unsafe config_path {rel!r}'
            target = (path.parent / rel).resolve()
            assert target.is_relative_to(root.resolve()) and target.is_file(), f'Missing sub-agent {rel!r}'
            yield from walk_agents(load_yaml(target, root), target, root)
        elif isinstance(child, dict):
            yield from walk_agents(child, path, root)


def check_directory(root):
    """Check an unpacked submission directory against the competition rules."""
    paths = list(root.rglob('*'))
    for path in paths:
        assert not path.is_symlink(), f'Symlinks are not permitted: {path.relative_to(root)}'
    files = [p for p in paths if p.is_file()]
    for path in files:
        assert path.suffix.lower() in ALLOWED_EXTENSIONS, f'Disallowed file type: {path.relative_to(root)}'
    total = sum(p.stat().st_size for p in files)
    assert total < MAX_TOTAL_BYTES, f'Submission is {total} bytes, over the 3 GiB limit'
    assert (root / 'agent.yaml').is_file(), 'agent.yaml is not at the root'

    root_agent = load_yaml(root / 'agent.yaml', root)
    assert isinstance(root_agent, dict), 'agent.yaml must be a mapping'
    agents = {}
    for a, _path in walk_agents(root_agent, root / 'agent.yaml', root):
        assert a.get('name') and a['name'] not in agents, f"Agent names must be present and unique: {a.get('name')}"
        agents[a['name']] = a
        if a.get('agent_class') in WORKFLOW_CLASSES:
            assert a.get('sub_agents'), f"Workflow agent {a['name']} has no sub-agents"
            continue
        assert a.get('model') == EXPECTED_MODEL, f"Agent {a['name']} must use {EXPECTED_MODEL}"
        assert isinstance(a.get('instruction'), str) and a['instruction'].strip(), f"Agent {a['name']} has no instruction"
        tools = {t for t in a.get('tools') or [] if isinstance(t, str)}
        assert tools <= HARNESS_TOOLS, f"Unknown tools in {a['name']}: {sorted(tools - HARNESS_TOOLS)}"
        for skill in a.get('skills') or []:
            assert '..' not in Path(skill).parts and (root / skill / 'SKILL.md').is_file(), f'Skill {skill!r} has no SKILL.md'
        gen = a.get('generate_content_config') or {}
        assert not FORBIDDEN_GEN_FIELDS & set(gen), f'Forbidden generation fields: {FORBIDDEN_GEN_FIELDS & set(gen)}'
        if 'max_output_tokens' in gen:
            assert 1 <= gen['max_output_tokens'] <= 32768, 'max_output_tokens must be 1 to 32768'
        budget = (gen.get('thinking_config') or {}).get('thinking_budget')
        if budget is not None:
            assert 0 <= budget <= 32768, 'thinking_budget must be 0 to 32768'
            if 'max_output_tokens' in gen:
                assert budget < gen['max_output_tokens'], 'thinking_budget must leave room for the tool call'

    budgets = {}
    for name in ('eval_config.yaml', 'eval_config.yml'):
        if (root / name).is_file():
            raw = yaml.safe_load((root / name).read_text(encoding='utf-8')) or {}
            budgets = raw.get('evaluation', raw)
    assert set(budgets) <= BUDGET_KEYS, f'Unknown budget keys: {set(budgets) - BUDGET_KEYS}'
    return agents, budgets


def check_probe(agents, budgets):
    """The probe's own rules: D3's tree, with an installer that submits an empty patch if the install fails."""
    installer, coder = agents['toolkit_installer'], agents[CODER_NAME]
    coder_calls = budgets['max_tool_calls'] - 1  # one call goes to the installer
    assert f'{coder_calls} tool calls' in coder['instruction'] and f"{budgets['max_time_minutes']} minutes" in coder['instruction'], \\
        f'The coder prompt must state {coder_calls} tool calls and the time budget'
    assert not coder.get('skills'), 'The coder must not have skills'
    assert installer.get('tools') == ['submit_patch'] and installer.get('skills') == ['skills/toolkit'], \\
        'The installer has the toolkit skill and submit_patch, nothing else'
    assert installer.get('include_contents') == 'none', 'The installer must not see the conversation'
    assert 'TOOLKIT READY' in installer['instruction'] and 'submit_patch' in installer['instruction'], \\
        'The installer must submit when the install does not report TOOLKIT READY'
    for a in agents.values():
        assert '```' not in (a.get('instruction') or ''), f"Prompt of {a['name']} contains a code fence"


def build_zip(src, dest):
    """Deterministic zip: sorted names, fixed timestamps and permissions, no compression."""
    dest.unlink(missing_ok=True)
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_STORED) as zf:
        for path in sorted(p for p in src.rglob('*') if p.is_file()):
            info = zipfile.ZipInfo(path.relative_to(src).as_posix(), date_time=FIXED_DATE)
            info.external_attr = 0o644 << 16
            info.create_system = 3
            zf.writestr(info, path.read_bytes())


written = sorted(p.relative_to(SRC_DIR).as_posix() for p in SRC_DIR.rglob('*') if p.is_file())
assert written == sorted(FILES), f'Files written differ from the bundle: {sorted(set(written) ^ set(FILES))}'

agents, budgets = check_directory(SRC_DIR)
check_probe(agents, budgets)

WORKING_DIR.mkdir(parents=True, exist_ok=True)
build_zip(SRC_DIR, ZIP_PATH)

# Check the archive itself by unpacking it and running the same checks again
with zipfile.ZipFile(ZIP_PATH) as zf:
    assert zf.testzip() is None, 'Corrupt archive'
    names = zf.namelist()
    with tempfile.TemporaryDirectory() as unpacked:
        zf.extractall(unpacked)
        check_probe(*check_directory(Path(unpacked)))

sha = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert sha == EXPECTED_SHA256, f'Zip is {sha[:12]}, expected {EXPECTED_SHA256[:12]}: the files differ from the bundle'
print('Submission is valid, and its hash is the one recorded for this arm.\\n')
print(f'{ZIP_PATH}  {ZIP_PATH.stat().st_size} bytes')
print(f'sha256 {sha}')
print(f'Description tag: exp04 {ARM} sha256:{sha[:12]}')
for name in names:
    print(f'  {name}')
for a in agents.values():
    print(f"\\nAgent {a['name']}: {a.get('agent_class', 'LlmAgent')}, tools {a.get('tools')}, skills {a.get('skills')}")
    if a.get('generate_content_config'):
        print(f"  sampling {a['generate_content_config']}, prompt {len(a.get('instruction') or '')} characters")
print(f'\\nBudgets: {budgets}')
print(f'Output folder now holds: {sorted(p.name for p in WORKING_DIR.iterdir())}')
'''


def main() -> int:
    src = HERE / 'bundles' / ARM / 'submission'
    sha = bundle_sha256(src)
    files = sorted(p for p in src.rglob('*') if p.is_file())
    rels = [p.relative_to(src).as_posix() for p in files]
    folders = sorted({str(Path(r).parent) for r in rels if '/' in r})
    cells = [
        md(f'''
# Experiment 04: Make the submission for Q1, the skill-script probe

Builds `/kaggle/working/submission.zip` for experiment 04's probe `{ARM}` and checks it against the competition's submission rules, then stops. It uses only the Python standard library and PyYAML. No GPU, model, dataset or extra packages are needed: Kaggle runs the agent itself when it scores the zip.

**What the probe asks:** do skill scripts run on the scorer? It is experiment 02's D3 with one change. Its installer runs the toolkit's install script as D3's did. If the result doesn't say TOOLKIT READY, the installer submits an empty patch, which ends the task unsolved before the coder starts. So a score of 0.00 means the toolkit never installed on the scorer, and a score near D3's 8 of 58 means it did.

**How the files are written:** each file has its own `%%writefile` cell below, holding the file's text exactly as it is in `experiments/experiment-04/bundles/{ARM}/submission/`. Nothing is encoded, so every line can be read here. The zip is built deterministically, and the last cell refuses to finish unless its SHA-256 is `{sha[:12]}`, the hash recorded in `report.md`.

**Settings:** accelerator None, internet off, input the `gemma-4-developer-agent` competition data only.
'''),
        md('## Make the folders'),
        code(f'FILES = {rels!r}\nFOLDERS = {folders!r}\n' + SETUP),
        md('## Write the submission files'),
    ]
    cells += [writefile_cell(r, p.read_bytes()) for r, p in zip(rels, files)]
    cells += [
        md('''
## Validate and package

The checks follow the submission rules in the competition's `HARNESS_README.md`. The root is a `SequentialAgent`, so the checks follow each `config_path` and check every LLM agent in the tree. Then come the probe's own rules:
- the coder's prompt states `max_tool_calls` minus 1 calls, since the installer uses one;
- the coder has no skills;
- the installer has the toolkit skill and `submit_patch`, nothing else, and its prompt submits when the install doesn't report TOOLKIT READY.
'''),
        code(f'ARM = {ARM!r}\nEXPECTED_SHA256 = {sha!r}\nCODER_NAME = {CODER_NAME!r}\n' + VALIDATE),
    ]
    nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                                       'language_info': {'name': 'python'}},
          'nbformat': 4, 'nbformat_minor': 5}
    out = HERE / f'submit-{ARM}.ipynb'
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n')
    meta_dir = HERE / 'kaggle' / f'submit-{ARM}'
    meta_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        'id': f'bomera/experiment-04-submit-{ARM}',
        'title': f'Experiment 04 - Submit {ARM}',
        'code_file': out.name,
        'language': 'python',
        'kernel_type': 'notebook',
        'is_private': True,
        'enable_gpu': False,
        'enable_tpu': False,
        'enable_internet': False,
        'dataset_sources': [],
        'competition_sources': ['gemma-4-developer-agent'],
        'kernel_sources': [],
        'model_sources': [],
    }
    (meta_dir / 'kernel-metadata.json').write_text(json.dumps(meta, indent=2) + '\n')
    print(f'{out.name}: {len(files)} files, expected sha256 {sha}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
