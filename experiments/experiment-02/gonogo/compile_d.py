"""Compile arm D with the scorer's own compiler, then run its installer end to end
(experiment 02 plan, task 2.6).

Needs adk_submission 0.2.13, google-adk 1.36.1 and swegemma 0.2.11 (their wheels):

    uv run --python 3.12 --with <the four wheels> --with litellm python gonogo/compile_d.py

Checks:
1. validate_directory and the single-model rule pass, with the scorer's limits;
2. compile_submission builds SequentialAgent(installer, coder), the skill resolves from
   sub_agents/installer.yaml, and the coder carries no skill tools;
3. the run_skill_script wrapper ADK builds for scripts/install.py, written into a git
   repository and run the way AdkSandboxCodeExecutor runs it, installs the toolkit into
   .git/g4t, twice, leaving git status clean.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# python3 compile_d.py [ARM]: a toolkit arm under bundles/, d-toolkit by default.
ARM = sys.argv[1] if len(sys.argv) > 1 else 'd-toolkit'
BUNDLE = HERE.parent / 'bundles' / ARM / 'submission'


def tool_stubs() -> dict:
    def run_command(command: str) -> str:
        return ''

    def read_file(filepath: str, start_line: int | None = None, end_line: int | None = None) -> str:
        return ''

    def edit_file(filepath: str, old_string: str, new_string: str, allow_multiple: bool = False) -> str:
        return ''

    def write_file(filepath: str, content: str) -> str:
        return ''

    def get_status() -> str:
        return ''

    def submit_patch() -> str:
        return ''

    return {f.__name__: f for f in (run_command, read_file, edit_file, write_file, get_status, submit_patch)}


def main() -> int:
    from adk_submission import compile_submission, validate_directory
    from adk_submission.discovery import discover_declared_models
    from adk_submission.registry import ModelRegistry
    from google.adk.code_executors.base_code_executor import BaseCodeExecutor
    from google.adk.code_executors.code_execution_utils import CodeExecutionResult
    from google.adk.models.lite_llm import LiteLlm
    from google.adk.tools.skill_toolset import SkillToolset, _SkillScriptCodeExecutor
    from swegemma.config import build_submission_limits

    report = {}
    limits, gen_constraints = build_submission_limits()
    validate_directory(BUNDLE, limits=limits)
    models = discover_declared_models(BUNDLE)
    assert len(models) == 1, models
    model = next(iter(models))
    report['validate'] = f'ok, single model {model}'

    class NoExec(BaseCodeExecutor):
        def execute_code(self, invocation_context, code_execution_input):
            return CodeExecutionResult(stdout='', stderr='not used', output_files=[])

    registry = ModelRegistry()
    registry.register(model, LiteLlm(model='openai/gemma', api_base='http://127.0.0.1:8000/v1'))
    root = compile_submission(BUNDLE, tool_registry=tool_stubs(), model_registry=registry,
                              limits=limits, generation_constraints=gen_constraints,
                              code_executor=NoExec(), script_timeout=240)
    names = [type(root).__name__] + [f'{type(a).__name__}:{a.name}' for a in root.sub_agents]
    assert names == ['SequentialAgent', 'LlmAgent:toolkit_installer', 'LlmAgent:swe_toolkit_coder'], names
    installer, coder = root.sub_agents
    assert installer.include_contents == 'none'
    inst_toolsets = [t for t in installer.tools if isinstance(t, SkillToolset)]
    assert len(inst_toolsets) == 1 and not any(isinstance(t, SkillToolset) for t in coder.tools)
    coder_tools = sorted(getattr(t, '__name__', getattr(t, 'name', str(t))) for t in coder.tools)
    report['compile'] = {'tree': names, 'coder_tools': coder_tools,
                         'installer_tools': len(installer.tools), 'skills': list(inst_toolsets[0]._skills)}

    # Build the exact wrapper run_skill_script would run, and run it as the sandbox does.
    skill = inst_toolsets[0]._skills['toolkit']
    code = _SkillScriptCodeExecutor(NoExec(), 240)._build_wrapper_code(skill, 'scripts/install.py', None)
    report['wrapper_bytes'] = len(code)
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / 'workspace'
        (repo / 'pkg').mkdir(parents=True)
        (repo / 'pkg' / '__init__.py').write_text('def f():\n    return 1\n')
        for cmd in (['git', 'init', '-q'], ['git', '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-q', '--allow-empty', '-m', 'x'],
                    ['git', 'add', '-A'], ['git', '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-q', '-m', 'baseline']):
            subprocess.run(cmd, cwd=repo, check=True)
        outs = []
        for _ in range(2):
            target = repo / '.adk_exec_test.py'
            target.write_text(code)
            res = subprocess.run(['python3', str(target)], cwd=repo, capture_output=True, text=True, timeout=120,
                                 env={'PWD': str(repo), 'PATH': '/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin'})
            target.unlink()
            outs.append((res.returncode, res.stdout.strip(), res.stderr.strip()[-300:]))
        status = subprocess.run(['git', 'status', '--porcelain'], cwd=repo, capture_output=True, text=True).stdout
        installed = sorted(p.relative_to(repo / '.git' / 'g4t').as_posix() for p in (repo / '.git' / 'g4t').rglob('*.py'))
        check = subprocess.run(['python3', str(repo / '.git' / 'g4t' / 'outline.py'), 'pkg/__init__.py'], cwd=repo,
                               capture_output=True, text=True, env={'PWD': str(repo), 'PATH': '/usr/bin:/bin:/opt/homebrew/bin'})
    assert all(rc == 0 and 'TOOLKIT READY' in out for rc, out, _ in outs), outs
    assert status == '', status
    assert 'def f' in check.stdout, check.stdout + check.stderr
    report['install'] = {'runs': [o[1] for o in outs], 'git_status_clean': True, 'installed': installed,
                         'outline_after_install': check.stdout.strip().splitlines()[-1]}
    print(json.dumps(report, indent=1))
    (HERE / ('compile-d.json' if ARM == 'd-toolkit' else f'compile-{ARM}.json')).write_text(json.dumps(report, indent=1) + '\n')
    print('\nArm D compile and install: OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
