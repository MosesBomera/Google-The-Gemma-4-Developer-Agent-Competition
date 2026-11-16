"""Compile one experiment 04 bundle with the scorer's own compiler and print the agent tree.

    uv run --python 3.12 --with <adk_submission, google-adk, swegemma and adk_eval_core wheels> --with litellm \
        python tools/compile_check.py ARM          (run from experiments/experiment-04/)

Needs adk_submission 0.2.13, google-adk 1.36.1, swegemma 0.2.11 and adk_eval_core 0.1.0, the scorer's
versions. Ported from experiment 02's gonogo/compile_d.py, without its skill installer part.

Checks:
1. validate_directory passes with the scorer's limits, and every agent declares the one model;
2. compile_submission builds the tree, and each agent's tools are printed, so a missing or extra tool shows.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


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


def describe(agent) -> dict:
    tools = sorted(getattr(t, '__name__', None) or getattr(t, 'name', None) or type(t).__name__
                   for t in getattr(agent, 'tools', []) or [])
    node = {'class': type(agent).__name__, 'name': agent.name, 'tools': tools}
    if getattr(agent, 'sub_agents', None):
        node['sub_agents'] = [describe(a) for a in agent.sub_agents]
    for t in getattr(agent, 'tools', []) or []:
        if type(t).__name__ == 'AgentTool':
            node.setdefault('agent_tools', []).append(describe(t.agent))
    gen = getattr(agent, 'generate_content_config', None)
    if gen is not None:
        node['generate_content_config'] = gen.model_dump(exclude_none=True)
    return node


def main() -> int:
    from adk_submission import compile_submission, validate_directory
    from adk_submission.discovery import discover_declared_models
    from adk_submission.registry import ModelRegistry
    from google.adk.models.lite_llm import LiteLlm
    from swegemma.config import build_submission_limits

    arm = sys.argv[1]
    bundle = HERE / 'bundles' / arm / 'submission'
    limits, gen_constraints = build_submission_limits()
    validate_directory(bundle, limits=limits)
    models = discover_declared_models(bundle)
    assert len(models) == 1, f'more than one model declared: {models}'
    model = next(iter(models))

    registry = ModelRegistry()
    registry.register(model, LiteLlm(model='openai/gemma', api_base='http://127.0.0.1:8000/v1'))
    root = compile_submission(bundle, tool_registry=tool_stubs(), model_registry=registry,
                              limits=limits, generation_constraints=gen_constraints)
    print(json.dumps({'arm': arm, 'model': model, 'tree': describe(root)}, indent=1, default=str))
    print(f'\n{arm}: validate and compile OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
