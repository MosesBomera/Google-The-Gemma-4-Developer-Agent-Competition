"""Write a fresh, self-contained submission notebook for one experiment 02 arm.

    python3 make_submit_notebook.py ARM     writes submit-ARM.ipynb and kaggle/submit-ARM/kernel-metadata.json

The notebook writes every file of bundles/ARM/submission/ in its own cells, checks the
result against the competition's submission rules and the arm's own rules, builds the
deterministic zip, and refuses to finish unless the zip's SHA-256 is the arm's recorded
hash. Like experiment 01's submit.ipynb it needs only the standard library and PyYAML,
no GPU and no datasets. YAML and Markdown files are written as plain text so they can be
read in the notebook; Python and licence files are base64, so every byte is exact.
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_bundles import bundle_sha256  # noqa: E402

PLAIN = {'.yaml', '.yml', '.md'}


def md(text: str) -> dict:
    return {'cell_type': 'markdown', 'metadata': {}, 'source': text.strip('\n').splitlines(keepends=True)}


def code(text: str) -> dict:
    return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [],
            'source': text.strip('\n').splitlines(keepends=True)}


def file_cell(rel: str, data: bytes) -> dict:
    text = data.decode('utf-8')
    if Path(rel).suffix in PLAIN and '"""' not in text and '\\' not in text and text.endswith('\n'):
        return code(f'write({rel!r}, """\\\n{text}""")')
    b64 = base64.b64encode(data).decode()
    lines = '\n'.join(f'    {b64[i:i + 100]!r}' for i in range(0, len(b64), 100))
    return code(f'write_b64({rel!r}, (\n{lines}\n))')


SETUP = '''
import base64
import hashlib
import shutil
import tempfile
import zipfile
from pathlib import Path

import yaml

SRC_DIR = Path('/tmp/submission')
if SRC_DIR.exists():
    shutil.rmtree(SRC_DIR)


def write(rel_path, text):
    path = SRC_DIR / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode('utf-8'))
    print(f'Wrote {rel_path} ({len(text.encode())} bytes)')


def write_b64(rel_path, b64):
    data = base64.b64decode(''.join(b64))
    path = SRC_DIR / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(f'Wrote {rel_path} ({len(data)} bytes, from base64)')
'''

VALIDATE_HEAD = '''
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


'''

TOOLKIT_RULES = '''def check_toolkit_arm(agents, budgets):
    """The toolkit arm's own rules (plan task 2.6)."""
    installer, coder = agents['toolkit_installer'], agents[CODER_NAME]
    coder_calls = budgets['max_tool_calls'] - 1  # one call goes to the installer
    assert f'{coder_calls} tool calls' in coder['instruction'] and f"{budgets['max_time_minutes']} minutes" in coder['instruction'], \\
        f'The coder prompt must state {coder_calls} tool calls (max_tool_calls minus the install call) and the time budget'
    assert not coder.get('skills'), 'The coder must not have skills'
    assert not installer.get('tools') and installer.get('skills') == ['skills/toolkit'], 'The installer has only the toolkit skill'
    assert installer.get('include_contents') == 'none', 'The installer must not see the conversation'
    for a in agents.values():
        assert '```' not in (a.get('instruction') or ''), f"Prompt of {a['name']} contains a code fence"


'''

VALIDATE_TAIL = '''def build_zip(src, dest):
    """Deterministic zip: sorted names, fixed timestamps and permissions, no compression."""
    dest.unlink(missing_ok=True)
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_STORED) as zf:
        for path in sorted(p for p in src.rglob('*') if p.is_file()):
            info = zipfile.ZipInfo(path.relative_to(src).as_posix(), date_time=FIXED_DATE)
            info.external_attr = 0o644 << 16
            info.create_system = 3
            zf.writestr(info, path.read_bytes())


agents, budgets = check_directory(SRC_DIR)
check_toolkit_arm(agents, budgets)

WORKING_DIR.mkdir(parents=True, exist_ok=True)
build_zip(SRC_DIR, ZIP_PATH)

# Check the archive itself by unpacking it and running the same checks again
with zipfile.ZipFile(ZIP_PATH) as zf:
    assert zf.testzip() is None, 'Corrupt archive'
    names = zf.namelist()
    with tempfile.TemporaryDirectory() as unpacked:
        zf.extractall(unpacked)
        check_toolkit_arm(*check_directory(Path(unpacked)))

sha = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert sha == EXPECTED_SHA256, f'Zip is {sha[:12]}, expected {EXPECTED_SHA256[:12]}: the files differ from the bundle'
print('Submission is valid, and its hash is the one recorded for this arm.\\n')
print(f'{ZIP_PATH}  {ZIP_PATH.stat().st_size} bytes')
print(f'sha256 {sha}')
print(f'Description tag: exp02 {ARM} sha256:{sha[:12]}')
for name in names:
    print(f'  {name}')
for a in agents.values():
    print(f"\\nAgent {a['name']}: {a.get('agent_class', 'LlmAgent')}, tools {a.get('tools')}, skills {a.get('skills')}")
    if a.get('generate_content_config'):
        print(f"  sampling {a['generate_content_config']}, prompt {len(a.get('instruction') or '')} characters")
print(f'\\nBudgets: {budgets}')
print(f'Output folder now holds: {sorted(p.name for p in WORKING_DIR.iterdir())}')
'''

PACE_RULES = '''def check_pace_arm(agents, budgets):
    """Arm B's own rules: one LLM agent, whose prompt states the call and time budgets."""
    assert list(agents) == [CODER_NAME], f'Arm B is the single agent {CODER_NAME}, found {sorted(agents)}'
    coder = agents[CODER_NAME]
    assert f"{budgets['max_tool_calls']} tool calls" in coder['instruction'] and f"{budgets['max_time_minutes']} minutes" in coder['instruction'], \\
        f"The prompt must state {budgets['max_tool_calls']} tool calls and {budgets['max_time_minutes']} minutes"
    assert not coder.get('skills'), 'Arm B has no skills'
    assert '```' not in coder['instruction'], 'The prompt contains a code fence'


'''

# The toolkit arms' notebooks come out byte for byte as they were submitted (D, D3).
FORMATS_MD = {
    'toolkit': 'YAML and Markdown files are plain text. Python files and the pyflakes licence are base64, so no character can change on the way.',
    'pace': 'This arm has only YAML and Markdown files, all written as plain text.',
}

RULES_MD = {
    'toolkit': '''
## Validate and package

The checks follow the submission rules in the competition's `HARNESS_README.md`. The root is a `SequentialAgent`, so the checks follow each `config_path` and check every LLM agent in the tree. Then come the toolkit arm's own rules (plan task 2.6):
- the coder's prompt states `max_tool_calls` minus 1 calls, since the installer uses one;
- the coder has no skills;
- the installer has only the toolkit skill and no tools.
''',
    'pace': '''
## Validate and package

The checks follow the submission rules in the competition's `HARNESS_README.md`. Then come arm B's own rules:
- it is one LLM agent, `swe_pace_agent`, with no sub-agents;
- its prompt states `max_tool_calls` calls and `max_time_minutes` minutes;
- it has no skills, and its prompt has no code fence.
''',
}

# arm: (the agent that writes the patch, which arm rules the notebook checks)
ARMS = {
    'b-pace': ('swe_pace_agent', 'pace'),
    'd-toolkit': ('swe_toolkit_coder', 'toolkit'),
    'd2-toolkit': ('swe_toolkit_coder', 'toolkit'),
    'd3-toolkit': ('swe_toolkit_coder', 'toolkit'),
}


def validate_code(kind: str) -> str:
    if kind == 'toolkit':
        return VALIDATE_HEAD + TOOLKIT_RULES + VALIDATE_TAIL
    return VALIDATE_HEAD + PACE_RULES + VALIDATE_TAIL.replace('check_toolkit_arm(', 'check_pace_arm(')


def main() -> int:
    arm = sys.argv[1]
    coder_name, kind = ARMS[arm]
    src = HERE / 'bundles' / arm / 'submission'
    sha = bundle_sha256(src)
    files = sorted(p for p in src.rglob('*') if p.is_file())
    file_cells = [file_cell(p.relative_to(src).as_posix(), p.read_bytes()) for p in files]
    if kind == 'pace':
        assert not any('write_b64(' in ''.join(c['source']) for c in file_cells), 'a file would be base64, not plain text'
    cells = [
        md(f'''
# Experiment 02: Make the submission for arm {arm}

Builds `/kaggle/working/submission.zip` for experiment 02's arm `{arm}` and checks it against the competition's submission rules, then stops. It uses only the Python standard library and PyYAML. No GPU, model, dataset or extra packages are needed: Kaggle runs the agent itself when it scores the zip.

Every submission file is written out in the cells below, copied byte for byte from `experiments/experiment-02/bundles/{arm}/submission/` by `make_submit_notebook.py`. {FORMATS_MD[kind]} The zip is built deterministically, and the last cell refuses to finish unless its SHA-256 is `{sha[:12]}`, the hash recorded in `results.md`.

**Settings:** accelerator None, internet off, input the `gemma-4-developer-agent` competition data only.
'''),
        md('## Write the submission files'),
        code(SETUP),
    ]
    cells += file_cells
    cells += [
        md(RULES_MD[kind]),
        code(f'ARM = {arm!r}\nEXPECTED_SHA256 = {sha!r}\nCODER_NAME = {coder_name!r}\n' + validate_code(kind)),
    ]
    nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                                       'language_info': {'name': 'python'}},
          'nbformat': 4, 'nbformat_minor': 5}
    out = HERE / f'submit-{arm}.ipynb'
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n')
    meta_dir = HERE / 'kaggle' / f'submit-{arm}'
    meta_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        'id': f'bomera/experiment-02-submit-{arm}',
        'title': f'Experiment 02 - Submit {arm}',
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
