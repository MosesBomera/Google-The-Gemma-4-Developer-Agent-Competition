"""Write a fresh, self-contained submission notebook for one experiment 04 arm.

    python3 make_submit_notebook.py ARM     writes submit-ARM.ipynb and kaggle/submit-ARM/kernel-metadata.json

Copied from experiment 04's script, for single-agent arms (P2 and the arms built on it).
The notebook writes every file of bundles/ARM/submission/ in its own cells, checks the result
against the competition's submission rules and the arm's own rules, builds the deterministic
zip, and refuses to finish unless the zip's SHA-256 is the hash of the bundle it was made from,
the one recorded in report.md. It needs only the standard library and PyYAML, no GPU and no
datasets. Every file is YAML or Markdown, written as plain text so it can be read in the notebook.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_bundles import bundle_sha256  # noqa: E402

PLAIN = {'.yaml', '.yml', '.md'}

# arm: the one agent that writes the patch
ARMS = {
    'p2-eight-minutes': 'swe_pace_agent',
    'c8-memory-guard': 'swe_pace_agent',
    'l8-names': 'swe_pace_agent',
    'c8s-show': 'swe_pace_agent',
    'k36-calls': 'swe_pace_agent',
    'r1-numbered-reads': 'swe_pace_agent',
    's1-conductor': 'solve',
    's3-recover': 'solve',
    's4-room': 'solve',
    's3-cap3072': 'solve',
    't1-temperature': 'swe_pace_agent',
}
# arms whose root agent hands the task to the coder through an agent_tool (S1, report.md section 2.7):
# (root name, the coder's config, the configs of any other helpers, which must have no tools; S3, section 2.9)
CONDUCTORS = {
    's1-conductor': ('conductor', 'sub_agents/solve.yaml', ()),
    's3-recover': ('conductor', 'sub_agents/solve.yaml', ('sub_agents/check.yaml',)),
    's4-room': ('conductor', 'sub_agents/solve.yaml', ('sub_agents/check.yaml',)),
    's3-cap3072': ('conductor', 'sub_agents/solve.yaml', ('sub_agents/check.yaml',)),
}


def md(text: str) -> dict:
    return {'cell_type': 'markdown', 'metadata': {}, 'source': text.strip('\n').splitlines(keepends=True)}


def code(text: str) -> dict:
    return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [],
            'source': text.strip('\n').splitlines(keepends=True)}


def file_cell(rel: str, data: bytes) -> dict:
    text = data.decode('utf-8')
    assert Path(rel).suffix in PLAIN, f'{rel}: only YAML and Markdown files are expected in this arm'
    assert '"""' not in text and '\\' not in text and text.endswith('\n'), f'{rel}: cannot be written as a plain string'
    return code(f'write({rel!r}, """\\\n{text}""")')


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


def write(rel_path, text):
    path = SRC_DIR / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode('utf-8'))
    print(f'Wrote {rel_path} ({len(text.encode())} bytes)')
'''

VALIDATE = '''
EXPECTED_MODEL = 'gemma-4-31b-it-qat-w4a16-ct'
MAX_TOTAL_BYTES = 3 * 1024**3
ALLOWED_EXTENSIONS = {'.yaml', '.yml', '.md', '.txt', '.py', '.json', '.safetensors'}
HARNESS_TOOLS = {
    'run_command', 'submit_patch', 'get_status', 'read_file', 'edit_file', 'write_file',
    'get_code_neighbors', 'search_similar_code', 'get_code_subgraph',
}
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


def check_gen(gen):
    assert not FORBIDDEN_GEN_FIELDS & set(gen), f'Forbidden generation fields: {FORBIDDEN_GEN_FIELDS & set(gen)}'
    if 'max_output_tokens' in gen:
        assert 1 <= gen['max_output_tokens'] <= 32768, 'max_output_tokens must be 1 to 32768'
    budget = (gen.get('thinking_config') or {}).get('thinking_budget')
    if budget is not None:
        assert 0 <= budget <= 32768, 'thinking_budget must be 0 to 32768'
        if 'max_output_tokens' in gen:
            assert budget < gen['max_output_tokens'], 'thinking_budget must leave room for the tool call'


def check_directory(root):
    """Check an unpacked submission directory against the competition rules and the arm's shape."""
    paths = list(root.rglob('*'))
    for path in paths:
        assert not path.is_symlink(), f'Symlinks are not permitted: {path.relative_to(root)}'
    files = [p for p in paths if p.is_file()]
    for path in files:
        assert path.suffix.lower() in ALLOWED_EXTENSIONS, f'Disallowed file type: {path.relative_to(root)}'
    total = sum(p.stat().st_size for p in files)
    assert total < MAX_TOTAL_BYTES, f'Submission is {total} bytes, over the 3 GiB limit'
    assert (root / 'agent.yaml').is_file(), 'agent.yaml is not at the root'

    agent = load_yaml(root / 'agent.yaml', root)
    assert isinstance(agent, dict), 'agent.yaml must be a mapping'
    conductor = None
    if CONDUCTOR is not None:
        # The root is the conductor: harness tools plus the agent_tools listed for this arm, the coder
        # and any helpers. Helpers other than the coder have no tools, so they cost no tool calls.
        conductor, agent = agent, None
        name, coder_path, helper_paths = CONDUCTOR
        assert conductor.get('name') == name, f"The root agent must be {name}, found {conductor.get('name')}"
        assert conductor.get('model') == EXPECTED_MODEL, f'The conductor must use {EXPECTED_MODEL}'
        assert not conductor.get('sub_agents') and not conductor.get('skills'), 'The conductor has no sub-agents or skills'
        refs = [t['agent_tool'] for t in conductor.get('tools') or [] if isinstance(t, dict)]
        expected = sorted([coder_path, *helper_paths])
        assert sorted(r.get('config_path') for r in refs) == expected, f'The conductor must hold exactly these agent_tools: {expected}'
        assert all(r.get('skip_summarization') is False for r in refs), 'skip_summarization must be false'
        for helper_path in helper_paths:
            helper = load_yaml(root / helper_path, root)
            assert isinstance(helper, dict) and helper.get('model') == EXPECTED_MODEL, f'{helper_path} must use {EXPECTED_MODEL}'
            assert not helper.get('tools') and not helper.get('sub_agents') and not helper.get('skills'), f'{helper_path} must have no tools, sub-agents or skills'
            assert isinstance(helper.get('instruction'), str) and helper['instruction'].strip(), f'{helper_path} has no instruction'
            check_gen(helper.get('generate_content_config') or {})
        tools = {t for t in conductor['tools'] if isinstance(t, str)}
        assert tools <= HARNESS_TOOLS and 'submit_patch' in tools, f'Conductor tools: {sorted(tools)}'
        check_gen(conductor.get('generate_content_config') or {})
        agent = load_yaml(root / coder_path, root)
        assert isinstance(agent, dict), f'{coder_path} must be a mapping'
    assert agent.get('name') == CODER_NAME, f"The agent must be {CODER_NAME}, found {agent.get('name')}"
    assert not agent.get('sub_agents') and not agent.get('agent_class'), 'A single-agent arm has no sub-agents'
    assert agent.get('model') == EXPECTED_MODEL, f'The agent must use {EXPECTED_MODEL}'
    assert isinstance(agent.get('instruction'), str) and agent['instruction'].strip(), 'The agent has no instruction'
    tools = {t for t in agent.get('tools') or [] if isinstance(t, str)}
    assert tools <= HARNESS_TOOLS, f'Unknown tools: {sorted(tools - HARNESS_TOOLS)}'
    assert not agent.get('skills'), 'A single-agent arm has no skills'
    check_gen(agent.get('generate_content_config') or {})

    budgets = {}
    for name in ('eval_config.yaml', 'eval_config.yml'):
        if (root / name).is_file():
            raw = yaml.safe_load((root / name).read_text(encoding='utf-8')) or {}
            budgets = raw.get('evaluation', raw)
    assert set(budgets) <= BUDGET_KEYS, f'Unknown budget keys: {set(budgets) - BUDGET_KEYS}'
    text = agent['instruction']
    assert f"{budgets['max_tool_calls']} tool calls" in text and f"{budgets['max_time_minutes']} minutes" in text, \\
        f"The prompt must state {budgets['max_tool_calls']} tool calls and {budgets['max_time_minutes']} minutes"
    assert '```' not in text, 'The prompt contains a code fence'
    return agent, budgets, conductor


def build_zip(src, dest):
    """Deterministic zip: sorted names, fixed timestamps and permissions, no compression."""
    dest.unlink(missing_ok=True)
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_STORED) as zf:
        for path in sorted(p for p in src.rglob('*') if p.is_file()):
            info = zipfile.ZipInfo(path.relative_to(src).as_posix(), date_time=FIXED_DATE)
            info.external_attr = 0o644 << 16
            info.create_system = 3
            zf.writestr(info, path.read_bytes())


agent, budgets, conductor = check_directory(SRC_DIR)

WORKING_DIR.mkdir(parents=True, exist_ok=True)
build_zip(SRC_DIR, ZIP_PATH)

# Check the archive itself by unpacking it and running the same checks again
with zipfile.ZipFile(ZIP_PATH) as zf:
    assert zf.testzip() is None, 'Corrupt archive'
    names = zf.namelist()
    with tempfile.TemporaryDirectory() as unpacked:
        zf.extractall(unpacked)
        check_directory(Path(unpacked))

sha = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert sha == EXPECTED_SHA256, f'Zip is {sha[:12]}, expected {EXPECTED_SHA256[:12]}: the files differ from the bundle'
print('Submission is valid, and its hash is the one recorded for this arm.\\n')
print(f'{ZIP_PATH}  {ZIP_PATH.stat().st_size} bytes')
print(f'sha256 {sha}')
print(f'Description tag: exp04 {ARM} sha256:{sha[:12]}')
for name in names:
    print(f'  {name}')
if conductor is not None:
    print(f"\\nRoot agent {conductor['name']}: tools {conductor.get('tools')}")
    print(f"  sampling {conductor.get('generate_content_config')}, prompt {len(conductor['instruction'])} characters")
print(f"\\nAgent {agent['name']}: tools {agent.get('tools')}")
print(f"  sampling {agent.get('generate_content_config')}, prompt {len(agent['instruction'])} characters")
print(f'\\nBudgets: {budgets}')
print(f'Output folder now holds: {sorted(p.name for p in WORKING_DIR.iterdir())}')
'''


def main() -> int:
    arm = sys.argv[1]
    coder_name = ARMS[arm]
    conductor = CONDUCTORS.get(arm)
    src = HERE / 'bundles' / arm / 'submission'
    sha = bundle_sha256(src)
    files = sorted(p for p in src.rglob('*') if p.is_file())
    cells = [
        md(f'''
# Experiment 04: Make the submission for arm {arm}

Builds `/kaggle/working/submission.zip` for experiment 04's arm `{arm}` and checks it against the competition's submission rules, then stops. It uses only the Python standard library and PyYAML. No GPU, model, dataset or extra packages are needed: Kaggle runs the agent itself when it scores the zip.

Every submission file is written out in the cells below, copied byte for byte from `experiments/experiment-04/bundles/{arm}/submission/` by `make_submit_notebook.py`. All of them are YAML or Markdown, written as plain text. The zip is built deterministically, and the last cell refuses to finish unless its SHA-256 is `{sha[:12]}`, the hash recorded in `report.md`.

**Settings:** accelerator None, internet off, input the `gemma-4-developer-agent` competition data only.
'''),
        md('## Write the submission files'),
        code(SETUP),
    ]
    cells += [file_cell(p.relative_to(src).as_posix(), p.read_bytes()) for p in files]
    if conductor:
        helpers = ''.join(f', `{h}`' for h in conductor[2])
        shape = (f'- the root agent, `{conductor[0]}`, holds harness tools and exactly these `agent_tool`s: `{conductor[1]}`{helpers}, '
                 f'each with `skip_summarization` false;\n'
                 + (f'- each helper other than the coder has no tools, sub-agents or skills;\n' if conductor[2] else '')
                 + f'- the coder, `{coder_name}`, is one LLM agent with no sub-agents and no skills;')
    else:
        shape = f'- it is one LLM agent, `{coder_name}`, with no sub-agents and no skills;'
    cells += [
        md(f'''
## Validate and package

The checks follow the submission rules in the competition's `HARNESS_README.md`. Then come the arm's own rules:
{shape}
- its prompt states `max_tool_calls` calls and `max_time_minutes` minutes, and has no code fence.
'''),
        code(f'ARM = {arm!r}\nEXPECTED_SHA256 = {sha!r}\nCODER_NAME = {coder_name!r}\nCONDUCTOR = {conductor!r}\n' + VALIDATE),
    ]
    nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                                       'language_info': {'name': 'python'}},
          'nbformat': 4, 'nbformat_minor': 5}
    out = HERE / f'submit-{arm}.ipynb'
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n')
    meta_dir = HERE / 'kaggle' / f'submit-{arm}'
    meta_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        'id': f'bomera/experiment-04-submit-{arm}',
        'title': f'Experiment 04 - Submit {arm}',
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
