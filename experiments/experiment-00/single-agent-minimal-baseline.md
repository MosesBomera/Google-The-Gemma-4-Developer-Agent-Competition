# Experiment 00: Single-Agent Minimal Baseline

**Created:** 2026-11-01
**Status:** In progress

## Goal

Prove the full pipeline works and get a first baseline score. This experiment is not trying to score high. It uses the simplest reasonable agent, so that anything that breaks is easy to trace and later experiments have something to compare against.

## Hypothesis

One 31B agent with six harness tools and a short workflow prompt can resolve a measurable share of tasks within about 5 minutes per task. Its failures will show which addition is worth trying first.

## Submission

Everything below is new unless noted. Sampling values and the 60-second command timeout are kept from `data/sample_submission.zip`.

```text
submission/
├── agent.yaml
├── eval_config.yaml
├── configs/sampling.yaml
└── prompts/system.md
```

### `agent.yaml`

```yaml
name: swe_baseline_agent
model: gemma-4-31b-it-qat-w4a16-ct
instruction: !include prompts/system.md
tools:
  - run_command
  - read_file
  - edit_file
  - write_file
  - get_status
  - submit_patch
generate_content_config: !include configs/sampling.yaml
```

### `configs/sampling.yaml`

```yaml
temperature: 0.2
top_p: 0.95
max_output_tokens: 16384
thinking_config:
  thinking_budget: 4096
  include_thoughts: true
```

### `eval_config.yaml`

```yaml
evaluation:
  timeout_seconds: 60
  max_tool_calls: 40
  max_time_minutes: 5
  max_turns: 60
```

These budgets are starting guesses. There are 12 hours for about 120 tasks, which averages 6 minutes per task if tasks run one at a time, and those 12 hours include sandbox setup. If every task used its full 5 minutes and setup took 1 minute, a sequential run would have no margin. Milestone 6 replaces this guess with measured timing.

### `prompts/system.md`

```markdown
You are an expert software engineer fixing an issue in a Python repository.

Workflow:
1. Use grep through run_command to find the relevant code, then read only the lines you need.
2. If it is quick, reproduce the issue with a script in /tmp.
3. Fix the source code with small, focused edit_file calls.
4. Run only the targeted test file for the code you changed. Never run the full test suite.
5. If a test fails for a reason unrelated to the issue, ignore it.
6. Call submit_patch as your very last action.

Rules:
- Never modify test files, conftest.py, pytest.ini, pyproject.toml, tox.ini, or setup.cfg.
- Keep scratch files in /tmp, never in /workspace.
- Do not refactor or reformat unrelated code.
- Keep your reasoning short. Act instead of over-analysing.
- Check that submit_patch reports files_changed > 0.
```

## Out of scope

Each of these stays out until the failure breakdown gives a reason to add it:

- LoRA adapters
- Sub-agents and `ParallelAgent`
- Graph tools (`get_code_neighbors`, `search_similar_code`, `get_code_subgraph`)
- Skills
- Other model variants

## Dev set

Use 12 tasks from `data/tasks.jsonl`, kept fixed so later experiments can be compared directly.

| Repo | Training tasks | Dev tasks |
| :--- | ---: | ---: |
| `fastapi/fastapi` | 67 | 5 |
| `Textualize/rich` | 48 | 4 |
| `psf/requests` | 13 | 2 |
| `encode/httpx` | 1 | 1 |

Selection rule: sort each repo's `instance_id`s, then draw with Python's `random.Random(0)`. Save the IDs to `experiments/experiment-00/dev-set.txt`.

Twelve tasks is small: one task moves the score by about 8 percentage points. Use this set to find failures and catch regressions, not to judge small improvements.

## Local evaluation environment

A plain Kaggle notebook can't grade this dev set: only 3 of the 12 reference patches pass there, and 52 of 129 on the full training set. The `subprocess` sandbox sees Kaggle's packages, installs nothing from `wheels/`, and lacks test-only packages such as `inline_snapshot`.

Milestones 2 to 6 therefore run in a clean per-task environment, ported from Zbigniew Kirchner's public notebook "Gemma 4 Agent: Do Gold Patches Pass Locally?" (copy in `notebooks/misc/`). That notebook reports 127 of 129 reference patches passing, including all 12 dev tasks. Our port runs on Python 3.12 because `vllm` needs it, while most of that run used 3.13, so milestone 3 rechecks the dev set with the reference patches.

This changes local grading only. Nothing from it goes into `submission.zip`. Kaggle staff state that the hidden tasks validate at 100% with reference patches, so this limit should not apply to the leaderboard.

## Milestones

Everything runs on Kaggle L4x4 notebooks.

| # | Milestone | Done when |
| :--- | :--- | :--- |
| 1 | Valid package | `submission.zip` has `agent.yaml` at the root and passes validation with one declared model |
| 2 | One task end to end | One task produces a non-empty patch that reaches Phase 2 grading |
| 3 | Fixed dev set | `dev-set.txt` is saved, no dev task resolves on unfixed code, and all 12 resolve with their reference patches |
| 4 | Local baseline | All 12 dev tasks have run with the budgets above, and the resolution rate is recorded |
| 5 | Failure breakdown | Every failed task has one label from the list below |
| 6 | Timing data | Mean, median, and max seconds per task are recorded, plus setup time, and total time is projected for 120 tasks |
| 7 | First Kaggle submission | The submission is accepted, finishes in time, and gets a leaderboard score |

### Failure labels

| Label | Meaning | Evidence |
| :--- | :--- | :--- |
| `empty-patch` | No source change was produced | `patches/`, `logs/` |
| `wrong-location` | The patch changed the wrong code | Patch vs. reference `patch` |
| `incomplete-fix` | FAIL_TO_PASS tests still fail | `test_outputs/` |
| `regression` | PASS_TO_PASS tests now fail | `test_outputs/` |
| `budget-exhausted` | Time, tool calls, or turns ran out | `logs/`, `task_results.jsonl` |
| `truncated-tool-call` | A tool call was cut off | `logs/`, `traces/` |
| `patch-apply-failed` | The patch could not be applied | `test_outputs/` |
| `junk-in-patch` | Scratch files caused the failure | `patches/` |

## Results

Fill in as the milestones complete.

| Metric | Value |
| :--- | :--- |
| Dev set resolution rate | |
| Leaderboard score | |
| Mean seconds per task | |
| Max seconds per task | |
| Mean setup seconds per task | |
| Projected total for 120 tasks | |
| Mean tool calls per task | |
| Submission runtime on Kaggle | |

| Failure label | Count |
| :--- | ---: |
| `empty-patch` | |
| `wrong-location` | |
| `incomplete-fix` | |
| `regression` | |
| `budget-exhausted` | |
| `truncated-tool-call` | |
| `patch-apply-failed` | |
| `junk-in-patch` | |

## Risks and unknowns

- **Running out of the 12 hours.** We don't know whether Stage 1 runs tasks in parallel, or whether finished patches survive a timeout. Stay well inside the limit: aim for a projected total under 10 hours.
- **Local runs may overstate the score.** Three of the four training repos dominate the dev set, while the hidden test repos are private. The gap between milestones 4 and 7 measures this.
- **Local grading is an approximation.** The hosts haven't confirmed which sandbox the scorer uses, and `rich_3782` depends on a pinned Pygments version found by trial. The gap between milestones 4 and 7 measures this too.
- **The 60-second command timeout may be too short.** Some targeted tests may need longer. Check for `TimeoutExceeded` in the logs during milestone 5.
- **The stale-docs problem.** Our README copy is from 2026-10-06. Check for an updated version before submitting.

## Choosing experiment 01

Change one thing, based on the largest failure label:

| Largest failure | Next experiment |
| :--- | :--- |
| `budget-exhausted` | Tune budgets, or test a smaller variant for more steps per minute |
| `wrong-location` | Add graph tools, or a read-only scout sub-agent |
| `incomplete-fix` or `regression` | Strengthen the verification steps in the prompt |
| `truncated-tool-call` | Lower `thinking_budget` and tighten the edit instructions |
| `empty-patch` | Read the transcripts and fix the prompt workflow |

## Dates

Today's remaining deadlines, all at 11:59 PM UTC:

| Date | Deadline |
| :--- | :--- |
| 2026-11-12 | Paper track (optional) |
| 2026-11-25 | Entry and team merger |
| 2026-12-02 | Final submission |
