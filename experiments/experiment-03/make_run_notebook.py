"""Write the run notebook and Kaggle metadata for one experiment 03 arm and task list.

    python3 make_run_notebook.py ARM TASK_LIST     writes run-ARM.ipynb and kaggle/ARM/kernel-metadata.run.json

templates/run-notebook.ipynb is experiment 02's run-b-pace.ipynb, copied unchanged. This script
makes the experiment 03 version of it: it sets the arm, the task list and the arm's bundle hash
in the settings cell, and changes the text and output names from experiment 02 to 03. Every
replacement must match exactly once, so a change in the template can't slip through silently.
The scorer-like sandbox, the agent loop and the grading are untouched.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_bundles import bundle_sha256  # noqa: E402

TEMPLATE = HERE / 'templates' / 'run-notebook.ipynb'
LABELS = {
    'b-pace': 'B (pacing, the base)',
    'p1-issue-check': 'P1 (issue check, no test suite)',
    'p2-eight-minutes': 'P2 (8 minutes)',
    'p1b-no-tests': 'P1b (no test suite, import check kept)',
    'd3-toolkit': 'D3 (toolkit, 36 calls)',
    'c-memory': 'C (pinned issue and state line)',
    'l-change-list': 'L (change list, one propagation search, whole-function edits)',
    'c8-memory': 'C8 (pinned issue and state line, 8 minutes)',
}


def disguised_replacements() -> list[tuple[str, str]]:
    """Point the notebook at the disguised set and give every alias repo its original's setup."""
    from tools.disguise import ALIASES
    alias_of = {alias: original for original, (alias, _, _) in ALIASES.items()}
    prefix = {original.split('/')[1]: p for original, (_, p, _) in ALIASES.items()}
    block = (
        "\n\n# Disguised set (experiment 03, E5): every alias repo is set up as its original, and disguised task\n"
        "# IDs keep their original's calibration. Only the alias package has no wheel: the original package\n"
        "# is installed like any other, as it is for a private repo on the scorer. inline-snapshot's pytest\n"
        "# plugin imports rich, so leaving rich out breaks every tessel task (first check, 2026-11-10).\n"
        f"ALIAS_OF = {alias_of!r}\n"
        f"ALIAS_PREFIX = {prefix!r}\n"
        "for alias, original in ALIAS_OF.items():\n"
        "    OWN_PACKAGE[alias] = alias.split('/')[1]\n"
        "    for repos in ONLY_FOR.values():\n"
        "        if original in repos:\n"
        "            repos.add(alias)\n"
        "CALIBRATION.update({ALIAS_PREFIX[tid.split('_')[0]] + '_' + tid.split('_')[1]: picks\n"
        "                    for tid, picks in list(CALIBRATION.items())})"
    )
    return [
        ("TASKS_PATH = DATA_DIR / 'tasks.jsonl'",
         "TASKS_PATH = INPUTS_DIR / 'disguised' / 'disguised-tasks.jsonl'   # the disguised set: tools/disguise_all.py"),
        ("snapshots_dir=DATA_DIR / 'snapshots',", "snapshots_dir=INPUTS_DIR / 'disguised' / 'snapshots',"),
        ("CALIBRATION = {'rich_3782': {'pygments': '2.19.2'}}", "CALIBRATION = {'rich_3782': {'pygments': '2.19.2'}}" + block),
    ]


def ood45_replacements() -> list[tuple[str, str]]:
    """Run OOD-45 (rodrigospalma/ood45-bugfix-split) through the dataset's own tools/ood45_harness.py.

    The harness installs each task's dependencies from the dataset's per-repo wheel sets, in the subprocess
    sandbox as the harness itself creates it (system site-packages on), so our scorer-like setup_env and the
    sandbox override are switched off. Each repo gets its own evaluator, because its wheels_dir differs.
    """
    return [
        ("TASKS_PATH = DATA_DIR / 'tasks.jsonl'\ntasks_by_id = {t.instance_id: t for t in load_tasks(TASKS_PATH)}\n",
         "# OOD-45: 44 bug fixes from 17 other repositories (experiment 01, section 2.2). Its harness was read in full\n"
         "# before use. g2 is the original PR or issue text, mined the way the competition's tasks are; g1 is a rewrite.\n"
         "OOD_STATEMENTS = 'g2'\n"
         "OOD_DIR = next(INPUT_DIR.glob('**/tools/ood45_harness.py')).parents[1]\n"
         "os.environ['OOD45_ENV_LOG'] = str(RESULTS_DIR / 'ood_env_install.jsonl')\n"
         "sys.path.insert(0, str(OOD_DIR / 'tools'))\n"
         "import ood45_harness as ood\n"
         "OOD_RUN = ood.setup(OOD_DIR)   # checks swegemma's version, links the wheel sets, patches the installer\n"
         "TASKS_PATH = OOD_DIR / 'tasks.jsonl'\n"
         "tasks_by_id = {i: pair[OOD_STATEMENTS] for i, pair in OOD_RUN.tasks.items()}\n"
         "print(f'OOD-45 from {OOD_DIR}, statements {OOD_STATEMENTS}, wheel set {OOD_RUN.wheel_set}')\n"),
        ("verification.install_test_dependencies = setup_env\nagent_runner.install_test_dependencies = setup_env\n",
         "# OOD-45: ood45_harness.setup() has routed install_test_dependencies to its own installer; setup_env is unused.\n"),
        ("        self.sandbox = self.docker = SubprocessManager(timeout_seconds=300, system_site_packages=False)\n",
         "        # OOD-45: keep the harness's own subprocess sandbox (system site-packages on), as the dataset validated it.\n"),
        ("def make_evaluator(results_dir):\n", "def make_evaluator(results_dir, wheels_dir):\n"),
        ("        snapshots_dir=DATA_DIR / 'snapshots',\n", "        snapshots_dir=OOD_RUN.snapshots,\n"),
        ("        wheels_dir=DATA_DIR / 'wheels',\n", "        wheels_dir=wheels_dir,\n"),
        ("    evaluator = make_evaluator(results_dir)\n", "    evaluators = {}   # OOD-45: one per repo, each with its own wheel set\n"),
        ("            result = run_sync(evaluator.evaluate_task, task=task, task_index=idx, total_tasks=len(task_list))\n",
         "            if task.repo not in evaluators:\n"
         "                evaluators[task.repo] = make_evaluator(results_dir, OOD_RUN.wheels_for(task.repo))\n"
         "            result = run_sync(evaluators[task.repo].evaluate_task, task=task, task_index=idx, total_tasks=len(task_list))\n"),
    ]


def main() -> int:
    arm, task_list = sys.argv[1], sys.argv[2]
    assert (HERE / 'bundles' / arm / 'submission' / 'agent.yaml').is_file(), f'no bundle for {arm}'
    assert (HERE / task_list).is_file(), f'no task list {task_list}'
    disguised = task_list.startswith('dev-set-disguised')
    ood45 = task_list.startswith('dev-set-ood45')
    # notebook, Kaggle folder and kernel slug
    large = task_list.startswith('dev-set-large')   # unused public tasks with larger fixes (E7): naming only
    name = f'{arm}-disguised' if disguised else f'{arm}-ood45' if ood45 else f'{arm}-large' if large else arm
    sha = bundle_sha256(HERE / 'bundles' / arm / 'submission')
    replacements = [
        ('# Experiment 02: Arm B (pacing), local run', f'# Experiment 03: Arm {LABELS[arm]}, local run'),
        ("Runs experiment 02's arm B (`bundles/b-pace/`) on a task list in a scorer-like sandbox, one task at a time, "
         "and saves everything the trace tools need. It covers task 1.3 of `experiments/experiment-02/implementation-plan.md`. "
         "Each arm has its own notebook and its own Kaggle notebook; change only `TASK_LIST_FILE` here. "
         "It is a copy of experiment 01's run notebook; only the settings cell, the bundle lookup and the output names differ.",
         f"Runs experiment 03's arm `{arm}` (`bundles/{arm}/`) on a task list in a scorer-like sandbox, one task at a time, "
         "and saves everything the trace tools need. `make_run_notebook.py` writes it from `templates/run-notebook.ipynb`, "
         "experiment 02's run notebook; only the settings cell, the text and the output names differ."),
        ('`bomera/g4dac-experiment-02-inputs`: `bundles/<arm>/submission/` and `dev-set-30.txt`, uploaded from `experiments/experiment-02/`',
         '`bomera/g4dac-experiment-03-inputs`: `bundles/<arm>/submission/` and the `dev-set-*.txt` task lists, uploaded from `experiments/experiment-03/`'),
        ('`kaggle/b-pace/kernel-metadata.run.json` pins it; push it with `sh kaggle/push.sh run b-pace`.',
         f'`kaggle/{name}/kernel-metadata.run.json` pins it; push it with `sh kaggle/push.sh run {name}`.'),
        ('/kaggle/working/experiment-02-<arm>-<run>-results.zip', '/kaggle/working/experiment-03-<arm>-<run>-results.zip'),
        ("ARM = 'b-pace'                   # this notebook's arm: bundles/b-pace/submission/ in the inputs dataset",
         f"ARM = {arm!r}   # this notebook's arm: bundles/{arm}/submission/ in the inputs dataset"),
        ("TASK_LIST_FILE = 'dev-set-30.txt'", f'TASK_LIST_FILE = {task_list!r}'),
        ("EXPECTED_BUNDLE_SHA256 = '8cd4cd2783904f4cfbaf0985813b8cf00592065352c66d78a3db1c2bca884426'",
         f'EXPECTED_BUNDLE_SHA256 = {sha!r}'),
        ("'Push with sh kaggle/push.sh run b-pace, which pins the starter image.'",
         f"'Push with sh kaggle/push.sh run {name}, which pins the starter image.'"),
        ("str(WORKING_DIR / f'experiment-02-{RUN_NAME}-{MODE}-results')", "str(WORKING_DIR / f'experiment-03-{RUN_NAME}-{MODE}-results')"),
        ("'experiment': '02',", "'experiment': '03',"),
    ] + (disguised_replacements() if disguised else []) + (ood45_replacements() if ood45 else [])
    nb = json.loads(TEMPLATE.read_text(encoding='utf-8'))
    sources = [''.join(c['source']) for c in nb['cells']]
    for old, new in replacements:
        hits = sum(s.count(old) for s in sources)
        assert hits == 1, f'{hits} matches in the template for: {old[:70]}'
        sources = [s.replace(old, new) for s in sources]
    leftover = [s for s in sources if 'experiment-02' in s or (arm != 'b-pace' and "'b-pace'" in s)]
    assert not leftover, 'experiment 02 names left in the notebook'
    for cell, src in zip(nb['cells'], sources):
        cell['source'] = src.splitlines(keepends=True)
        if cell['cell_type'] == 'code':
            cell['outputs'], cell['execution_count'] = [], None
    out = HERE / f'run-{name}.ipynb'
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n')

    meta_dir = HERE / 'kaggle' / name
    meta_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        'id': f'bomera/experiment-03-arm-{name}',
        'title': f'Experiment 03 - Arm {name}',
        'code_file': out.name,
        'language': 'python',
        'kernel_type': 'notebook',
        'is_private': True,
        'enable_tpu': False,
        'enable_internet': False,
        'competition_sources': ['gemma-4-developer-agent'],
        'kernel_sources': [],
        # The starter notebook's Python 3.12 image, as in experiment 02: the wheelhouse is cp312 only.
        'docker_image': 'gcr.io/kaggle-private-byod/python@sha256:37c64f7dd9c54116ecd1bcc88817c5469b88387388fade02bfa8bf3fc647d461',
        'dataset_sources': [
            'metric/gemma-4-developer-agent-wheelhouse',
            'zbigniewkirchner/gemma-4-agent-local-eval-wheels',
            'zbigniewkirchner/gemma-4-agent-local-eval-pythons',
            'bomera/g4dac-experiment-03-inputs',
        ] + (['rodrigospalma/ood45-bugfix-split'] if ood45 else []),
        'enable_gpu': True,
        'machine_shape': 'NvidiaL4',
        'model_sources': ['google/gemma-4/Other/gemma-4-31b-it-qat-w4a16-ct/2'],
    }
    (meta_dir / 'kernel-metadata.run.json').write_text(json.dumps(meta, indent=2) + '\n')
    # Same notebook with no GPU: it then runs check mode, grading the no-op and reference patches.
    check = {k: v for k, v in meta.items() if k != 'machine_shape'} | {'enable_gpu': False, 'model_sources': []}
    (meta_dir / 'kernel-metadata.check.json').write_text(json.dumps(check, indent=2) + '\n')
    print(f"{out.name}: arm {arm}, tasks {task_list}{' (disguised set)' if disguised else ' (OOD-45)' if ood45 else ''}, bundle {sha[:12]}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
