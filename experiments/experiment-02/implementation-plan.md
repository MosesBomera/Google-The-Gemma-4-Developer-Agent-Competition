# Experiment 02: Pacing, Memory and a Checking Toolkit, Implementation Plan

**Written:** 2026-11-06
**Status:** Closed on 2026-11-07. Arm D3 (toolkit, 36 calls, `8ab357e5b9ee`) solved 13 of 30 and is the base for experiment 03. Arm C was not run here, and is carried to experiment 03. See [results.md, Closing experiment 02](results.md#closing-experiment-02).

**Changes since writing (2026-11-06):**

- **Arm A is skipped.** Experiment 01's 30-task run (notebook version 6) is the control. The pairing is weaker; results.md says so.
- **B goes to the leaderboard only after its local verdict**, not before (task 0.7 replaced). The leaderboard slot is held by experiment 01's draw 2 in any case.
- **C and D wait for B's verdict before their GPU runs.** D's CPU go/no-go ran in the meantime.
- **The toolkit lives in `/workspace/.git/g4t`, not `/tmp/t`.** The local sandbox rewrites `/tmp` in commands, but not in the installer's Python, so the two paths would differ. Inside `.git` the path is the same in both sandboxes and never enters the patch.
- **`twins.py` is dropped from arm D.** It found 3 of 62 reference files in the replay (task 2.5). It stays in `toolkit/` for a redesign.
- **Arm B is rejected but its settings stay** (2026-11-07). 1 win, 0 losses, and 4 of 7 mechanism checks missed, all of them prompt instructions. The thinking cap and the end-after-submit reply worked, and cut the projection from 10.01 h to 8.86 h. D stays built on B, for that time.
- **One run notebook per arm** (2026-11-07). `run-local.ipynb` is split into `run-b-pace.ipynb` and `run-d-toolkit.ipynb`. Each has its own Kaggle notebook, `bomera/experiment-02-arm-<arm>`, pushed with `sh kaggle/push.sh run <arm>`. B's 30-task run predates the split: `bomera/experiment-02-local-run` version 1.
- **Experiment 01's draw 2 scored 0.15** (9 of 58), against draw 1's 0.13 (8 of 58).
**Base:** experiment 01, bundle `1b0385d9c574`: 9 of 30 on the dev set, 8 of 58 on the leaderboard, 10.01 h projected. See [experiment-01/results.md](../experiment-01/results.md).
**Background:** [results.md, sections 3.2 to 4.4](../experiment-01/results.md#phase-3-local-run-on-30-tasks), [promising-ideas-and-things-not-to-try.md](../../docs/promising-ideas-and-things-not-to-try.md).

---

## 1. Why this experiment

Experiment 01 matched the public recipe: 9 of 30 locally, as Budget-Fit does. The leader is at 17 of 58, about 7 tasks above the public average. Experiment 01's 21 failures show where the next tasks are:

| Problem | Evidence (30-task run) | Arm that targets it |
| :--- | :--- | :--- |
| Edits come too late or never | 8 tasks never edited; 10 of the 22 that did edited after call 12 | B |
| A few very long thinking turns | 2% of model calls used 28% of model time, about 94 s each | B |
| Lost calls from our own prompt | 16 `write_file` calls to `/tmp`, 3 `submit_patch` loops | B |
| Edits are not checked | 8 of the 13 failures that edited never ran pytest; 3 of them broke the import | B (prompt), D (tool) |
| Compaction forgets | 21 calls after a compaction repeated earlier calls; the issue text itself is summarised away | C |
| Partial fixes | 9 `incomplete-fix`; 1 clear twin miss here, 3 in the shakedown | D |

Arm B is experiment 01's own recommendation (results.md 4.4). Arms C and D are new: as far as the 2026-11-05 forum digest shows, nobody has published them. They come from reading the harness source.

### Source facts this plan relies on

Checked on 2026-11-06 in the local wheel cache (`adk_submission` 0.2.13, `swegemma` 0.2.11, `adk_eval_core` 0.1.0, `google-adk` 1.36.1).

| # | Fact | Where |
| :--- | :--- | :--- |
| S1 | `thinking_budget` is enforced. It becomes vLLM's `thinking_token_budget`, so 2,048 really caps a turn's thinking | `adk_submission/resolvers/generation.py:446-453` |
| S2 | Token compaction summarises every event except the last 5, **including the first user message**, which holds the issue. After the first compaction the agent sees only a summary of the issue | `google/adk/apps/compaction.py:239-268` |
| S3 | The instruction is never compacted, and `{problem_description}` in it is filled from session state | HARNESS_README 5.1; `google/adk/utils/instructions_utils.py` |
| S4 | The harness ends the loop on a text reply only once `submit_patch` has succeeded. So a text reply after submitting ends the task, and the installer's text reply in arm D can't end it early | `swegemma/harness/agent_runner.py:841-864` |
| S5 | No callbacks are registered for submissions. The YAML fields exist, but there is nothing to name in them | `adk_submission/resolvers/callbacks.py`; no `CallbackRegistry.register` in swegemma |
| S6 | A skill script runs inside the task's sandbox. All the skill's files are unpacked into a temporary directory that is then deleted, and the working directory is that directory, not `/workspace` | `google/adk/tools/skill_toolset.py:571-700`, `adk_eval_core/sandbox/base.py:176-221` |
| S7 | Declaring a skill adds about 350 tokens of instruction to that agent. The instruction contains backticked, JSON-quoted examples and "you MUST use `load_skill`". It also adds 4 tools; `run_skill_script` declares `args` (object or array), `short_options` (object) and `positional_args` (array) | `skill_toolset.py:61-88, 714-775, 939-945, 1062-1082` |

S6 and S7 shape arm D: skills go only on a one-call installer agent, never on the coder.

---

## 2. Goal and success criteria

**Goal.** Find which of three changes adds solved tasks, using paired local runs, and send the winner to the leaderboard.

**Hypotheses.**

- **B (pacing and prompt fixes):** the no-edit tasks fall from 8 to 4 or fewer of 30, and the solved count rises by about 2.
- **C (memory):** on top of B, the repeats after compaction fall by two thirds, and the solved count rises by about 1.
- **D (toolkit):** on top of its base, `regression` failures go to 0, and the edited failures that never ran a check fall to 2 or fewer. The solved count rises by 1 to 3.

Experiment 02 is done when all of these hold:

| # | Criterion | Measured by |
| :--- | :--- | :--- |
| 1 | Arms A, B and C have run paired on the 30 dev tasks, and D on the same tasks | `runs/<arm>/metrics.csv` |
| 2 | Each arm has a promote, hold or reject verdict under section 7 | `results.md` |
| 3 | The A-against-A noise is measured: experiment 01's run against arm A | `results.md` |
| 4 | The promoted bundle projects to the green band | Timing gate (section 6) |
| 5 | The promoted bundle is submitted; B is submitted early as the low-risk draw | Leaderboard |
| 6 | Experiment 03 is chosen from the failure labels | Section 9 |

---

## 3. Scope

**In scope**

- Four bundles: A (control), B, C, D.
- The toolkit: four scripts, an installer skill, offline tests, and a replay against experiment 01's saved patches.
- Copies of experiment 01's notebooks and trace tools, extended for arms and new metrics.
- Paired runs on `dev-set-30.txt`. OOD-44 only if a verdict is "hold" (section 7).
- Two leaderboard submissions or more.

**Out of scope**

- LoRA, E4B, graph tools, reviewer sub-agents. They are unchanged from experiment 01's list.
- Sampling changes beyond `thinking_budget` (temperature 1.0, `top_k` 64). Candidates for experiment 03.
- The contract-copy prompt work and a file-ranking tool. Public file-shortlist tools tied (8 against 9 of 31), and the contract-copy work is experiment 03's job.
- Dropping `write_file` or `read_file` from the tool list. That is held back so B tests one idea at a time.

---

## 4. The arms

### Folder layout

Everything experiment 02 runs lives in `experiments/experiment-02/`. Arm A is a byte-for-byte copy of experiment 01's bundle, not a pointer to it.

```text
experiments/experiment-02/
├── implementation-plan.md          this file
├── bundles/
│   ├── a-control/submission/       copy of experiment 01's bundle (1b0385d9c574)
│   ├── b-pace/submission/
│   ├── c-memory/submission/
│   └── d-toolkit/submission/       SequentialAgent: installer + coder, skills/toolkit/
├── toolkit/
│   ├── install.py  check.py  outline.py  twins.py  finish.py
│   ├── vendor/pyflakes/            vendored pyflakes 3.x (MIT), with its licence as .txt
│   ├── tests/                      offline tests on hand-built git repos
│   └── replay.py                   runs the toolkit on saved patches (task 2.5)
├── build_bundles.py                writes d-toolkit/skills/ from toolkit/, prints all four hashes
├── submit.ipynb                    copy of experiment 01's, with ARM and per-arm checks
├── run-local.ipynb                 copy of experiment 01's, with ARM and an allow-list of the four hashes
├── dev-set-30.txt                  copy of experiment 01's
├── tools/                          copies of trace_metrics.py and classify_call_failures.py, plus new metrics
├── kaggle/                         push.sh and metadata, new slugs
├── runs/<arm>/                     metrics.csv, call-failures.jsonl, meta.json per arm
├── results.csv
└── results.md
```

### Arm A: control

Experiment 01's bundle, unchanged. Running it again gives the pairing partner in the same notebook build. Together with experiment 01's run, it also gives a second measure of run-to-run noise on 30 tasks (criterion 3). If GPU quota is short, A can be skipped and experiment 01's run used as the control, recorded as a weaker pairing.

### Arm B: pacing and prompt fixes

| File | Change from A |
| :--- | :--- |
| `configs/sampling.yaml` | `thinking_budget: 2048` (was 4,096). `max_output_tokens` stays at 8,192 |
| `prompts/system.md` | Five changes, listed below. Draft in Appendix A |
| `agent.yaml` | `name: swe_pace_agent` |
| `eval_config.yaml` | Unchanged: 240 s / 28 calls / 7 min / 80 turns |

Prompt changes:

1. **Batched candidate listing.** The first `run_command` searches four to six distinctive issue terms at once and lists the matching files with hit counts.
2. **Edit deadline at call 10** (was 12). Locate in calls 1 to 6.
3. **Check right after the first edit.** Check that the package still imports, then run the module's test file. Experiment 01 asked for tests "from call 13", and 8 of 13 edited failures never ran them.
4. **Scratch files.** Say plainly that `write_file` and `edit_file` work only inside `/workspace`, and that scratch files are made with `run_command` in `/tmp`. This replaces "Keep scratch files in /tmp", which cost 16 calls.
5. **End after submitting.** Once `submit_patch` succeeds, the next reply is one sentence of plain text. Per S4, that ends the task and stops the `submit_patch` loops.

### Arm C: memory

B, plus two changes to the prompt only:

1. **Pin the issue.** End the system prompt with a short heading and `{problem_description}`. Per S2 and S3 the issue survives every compaction this way, with its exact names, messages and parameters. The cost is the issue's tokens on every call, which also brings the 14,336-token compaction trigger closer. `compactions_per_task` measures that.
2. **State line in the thinking.** Start each thinking step with one line: files read, edits made, the last check result, and the next step. Summaries keep thinking parts (results.md 2.5), so this line is the only progress record that survives compaction. Text next to tool calls is off limits (744844); this lives in the thinking.

The prompt checks allow exactly one brace pair, `{problem_description}`. Any other `{` would be read as a state variable and break the instruction. `{hints}` is left out: it is missing on most tasks, and a missing variable raises an error.

### Arm D: checking toolkit

The base is whichever of B and C is promoted, or B if neither is. D adds a toolkit of four scripts, which a one-call installer copies into the sandbox.

**Structure.**

```yaml
# agent.yaml
agent_class: SequentialAgent
name: swe_toolkit_pipeline
sub_agents:
  - config_path: sub_agents/installer.yaml
  - config_path: sub_agents/coder.yaml
```

- **`installer.yaml`:** an `LlmAgent` with `skills` set to the toolkit, `include_contents: none`, and no other tools. Its instruction: call `run_skill_script` once with skill name `toolkit` and file path `scripts/install.py`, then reply done. The skill's instruction and its array-argument tools (S7) are visible only to this agent, in a context of a few hundred tokens.
- **`coder.yaml`:** the base arm's coder, unchanged except for a toolkit paragraph in its prompt.
- **Why a pipeline and not a prompt rule:** "first, call X" setup steps were skipped in 11 of 16 tasks (747923). The pipeline always runs the installer.
- **Known pipeline cost:** every nudge restarts the pipeline (754636), so the installer runs again. `install.py` is safe to run twice and takes about 1 s. Each rerun costs one counted call, so D sets `max_tool_calls: 29`, keeping 28 for the coder, and the coder's prompt states 28.
- **The other option**, if the pipeline fails task 2.6: the installer as an `agent_tool` of the coder, called once at the start.

**The scripts.** `install.py` copies them to `/tmp/t/`. The coder runs them through `run_command`, so they never need `run_skill_script` arguments. None needs an argument except `outline.py`, which takes a file path. Each one finds the workspace itself (S6), prints at most 2,000 characters, and ends with a one-line verdict.

| Script | What it does | Failure it targets |
| :--- | :--- | :--- |
| `check.py` | Finds the changed `.py` files from `git diff`. Compiles them and imports the top-level package. Runs pyflakes on old and new versions and reports only *new* undefined names and broken imports. Picks up to 3 test files that mention the changed module or symbols and runs them with `-x -q`, 90 s in all. For any failing test, it reruns that test on the stashed baseline and labels it `NEW FAILURE` or `ALREADY FAILING`. Last line: `CHECK PASS` or `CHECK FAIL: <reason>` | The 3 import-breaking regressions (fastapi_13713, 14609, 13786); unverified edits |
| `twins.py` | For each changed function: other definitions with the same or paired name (`foo`/`afoo`, sync/async, `v1`/`v2`, same name in another module), definitions with similar code by AST, and callers if the signature changed. If the snapshot has history, also the files that most often changed with the edited file (`git log --name-only`) | rich_3676 (`default_styles.py`), and the shakedown's `segment.py`, `ahttpx` and `sse.py` |
| `outline.py PATH` | Classes and functions with line numbers, so the agent reads a 5,000-line file by symbol | fastapi_15800 (28 calls reading `routing.py` in pieces), fastapi_13713 (9 reads of one file) |
| `finish.py` | Lists untracked files. Deletes only clear scratch files (`repro*`, `scratch*`, and root-level `.py` files outside the package). Reverts edits to protected test and config files. Prints `git diff --stat` | 3 patches with scratch files, the `repro.py` in rich_3782 |

**Coder prompt paragraph (prose only, no literal command lines).** The tools are already in `/tmp/t`. After every source edit, run `check.py` there with python3 and act on its last line. Before submitting, run `twins.py` once, then `finish.py`. To find your way around a long file, use `outline.py` with the file's path.

---

## 5. Tasks

As in experiment 01: submit early, gather evidence while the submission is queued. Phases 1 and 2 overlap: Phase 1 uses the GPU, Phase 2 is CPU work.

### Phase 0: Bundles and the first submission (6 to 7 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 0.1 | Copy experiment 01's bundle to `bundles/a-control/submission/`, and its `dev-set-30.txt`, `run-local.ipynb`, `submit.ipynb`, `tools/` and `kaggle/` into this folder | Arm A hashes to `1b0385d9c574`; tool tests pass in the copy |
| 0.2 | Write arm B from section 4 and Appendix A | Files committed |
| 0.3 | Write arm C | Files committed |
| 0.4 | **Prompt checks** for B and C, as in experiment 01 section 3, with two changes: the brace rule allows exactly one `{problem_description}` in C, and a remeasured length. B must stay under Budget-Fit's 4,677 characters. C's fixed part must too; its issue text varies per task | All boxes ticked in `results.md` |
| 0.5 | Extend `submit.ipynb`: an `ARM` parameter, the arm's own budget check, and a check that `{problem_description}` is the only template variable | Builds A, B and C; every check passes; hashes are recorded |
| 0.6 | Extend `run-local.ipynb`: an `ARM` parameter, and an allow-list of the four bundle hashes instead of one | Check mode passes for A, B and C on 1 task |
| 0.7 | **Submit B** as soon as experiment 01's draw 2 has scored (one pending at a time). B is the lowest-risk change and the plan experiment 01 recommended. Its local verdict comes later. This draw is for timing and an early read, not the gate | Kaggle shows B pending; SHA-256 in `results.md` and the description |

### Phase 1: Paired runs A, B, C (7 to 9 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 1.1 | **New metrics** in `tools/trace_metrics.py` (the copy), each with a test: `long_turns` (model calls with more than 2,048 completion tokens), `rereads_after_compaction` (calls identical to one before the latest compaction), `submit_loops` (`submit_patch` calls after the first success), `checked_after_first_edit` (an import check, pytest or `check.py` within 3 calls of the first edit), `state_line_rate` (thinking steps that start with a state line), `issue_tokens` | 3 hand counts on experiment 01 traces match |
| 1.2 | Run arm A on `dev-set-30.txt` | 30 tasks in `runs/a-control/` |
| 1.3 | Run arm B | 30 tasks in `runs/b-pace/` |
| 1.4 | Run arm C | 30 tasks in `runs/c-memory/` |
| 1.5 | Metrics, call failures and failure labels for each arm, as in experiment 01's 3.2 and 3.3 | Tables in `results.md` |
| 1.6 | **Noise.** A against experiment 01's run: tasks that flip either way | Flip count in `results.md`. If it is above 6 of 30, raise the promotion bar in section 7 by 1 task |
| 1.7 | Verdicts for B and C (section 7), and D's base chosen | Lines in `results.md` |

Each run takes about 2.5 h of L4×4 time plus start-up, so about 7.5 h for the three. If quota runs short, run C on TPU v5e-8 with vllm-tpu (750907) for its solved count only. B must run on L4, because its main effect is on time.

### Phase 2: Toolkit, CPU only (7 to 10 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 2.1 | **Parser go/no-go.** Feed the installer's expected call, and calls with an empty `args`, a list `args`, a malformed list element, and `positional_args`, through the offline replay of vLLM 0.19.1's `gemma4` tool parser (way-forward report, section 11). Also feed the installer's full request, with the skill instruction and 4 tool schemas, to check it renders | No hang on any case. **Any hang stops arm D**, and the toolkit waits for experiment 03 with the `agent_tool` option |
| 2.2 | **Write the four scripts and `install.py`**, using only the standard library plus the vendored pyflakes | Each one runs in a fresh `python:3.12` container on a hand-built repo |
| 2.3 | **Offline tests** in `toolkit/tests/`: `check.py` catches a syntax error, an undefined name and a broken import, and tells a new failure from an already-failing one. `twins.py` finds an `a`-prefixed twin, a `v1`/`v2` pair and a caller of a changed signature. `finish.py` deletes `repro.py` but keeps a new `sse.py` inside the package. `install.py` can run twice. Every output stays under 2,000 characters | All pass |
| 2.4 | **Snapshot history.** In check mode, count `git rev-list --count HEAD` for the 30 dev snapshots | Counts in `results.md`. If most are 1, drop `twins.py`'s history part |
| 2.5 | **Replay on real patches** (`replay.py`, check mode, no GPU). Download experiment 01's `experiment-01-dev-30-run-results.zip`. For each task, apply the saved agent patch to the snapshot and run `check.py`. Then take the reference patch, apply only the hunks for its first file, and run `twins.py` | **`check.py`:** `CHECK FAIL` on all 3 regressions, and `CHECK PASS` on at least 8 of the 9 resolved patches. **`twins.py`:** lists at least half of the other reference files on the multi-file tasks. Below either bar, fix the script or drop it |
| 2.6 | **Build arm D** with `build_bundles.py`, on the base chosen in 1.7. Compile it with `adk_submission.compile_submission` locally to check field names and that the skill path resolves from `sub_agents/`. Add D's checks to `submit.ipynb`: `max_tool_calls` is 29, the coder's prompt states 28, the coder has no skills, the installer has no other tools | It compiles; the hash is recorded |
| 2.7 | **D shakedown, 3 tasks on L4** (fastapi_13713, rich_3676, fastapi_15800) | Installer runs in all 3; the coder ran `check.py` after its first edit; no hang. Time added per task is under 15 s |

### Phase 3: Arm D (10 to 11 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 3.1 | Run D on `dev-set-30.txt` | 30 tasks in `runs/d-toolkit/` |
| 3.2 | Metrics, labels and toolkit use: installer success rate, `check.py` runs per task, verdicts acted on, `twins.py` lists acted on | Tables in `results.md` |
| 3.3 | Verdict for D against its base's Phase 1 run (section 7) | Line in `results.md` |

### Phase 4: Decide and submit (11 to 12 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 4.1 | Timing projection for every promoted arm (section 6) | Band recorded |
| 4.2 | Submit the best promoted bundle. If B's leaderboard draw (0.7) has scored, record it as a count of tasks | Rows in `results.csv` |
| 4.3 | Resubmit the promoted bundle unchanged once, to start its spread | Second draw, or the reason it wasn't made |
| 4.4 | Choose experiment 03 (section 9) | Decision in `results.md` |

---

## 6. Timing gate

The same formula and bands as experiment 01's section 6:

```text
hours = (vLLM start-up + Σ min(agent_seconds, 420) × 120 / n + 30 × 120) / 3600
```

Green ≤ 11.0 h submit; amber 11.0 to 11.5 h only if no slower per task than arm A; red > 11.5 h don't submit. Experiment 01 sits at 10.01 h.

What each arm should do to time:

- **B** should be faster: `long_turns` goes to 0 by construction, and `submit_loops` stops. Running tests earlier adds some time back.
- **C** adds the issue's tokens to every prompt. Prefill is mostly cached, so the cost should be small, but compaction comes sooner.
- **D** adds the installer turn (about 5 to 10 s) and `check.py` runs of up to 90 s each. **D is the arm most at risk of amber.** If it projects amber, cut `check.py`'s test budget to 45 s before anything else.

---

## 7. Promotion gate

Every verdict is paired: the same 30 tasks, the arm against its base. A *win* is a task the arm solves and the base doesn't; a *loss* is the reverse.

| Verdict | Rule |
| :--- | :--- |
| **Promote** | Wins − losses ≥ 2, wins at least twice the losses, the arm's mechanism check passes, and timing is green |
| **Hold** | Wins − losses is 0 or 1 and the mechanism check passes. Settle it on OOD-44 (results.md 2.2) or with a second paired run, whichever quota allows. If neither is possible, keep a held prompt-only arm (B, C) and drop a held D |
| **Reject** | Wins − losses below 0, the mechanism check fails, any server hang, or red timing |

The bar is low because 30 tasks are few. Two runs of one bundle flipped 2 of 12 tasks. Task 1.6 measures this on 30 tasks and raises the bar if needed. The mechanism checks carry more of the decision because they are less noisy than the solved count.

**Mechanism checks.**

| Arm | Check | Base value (experiment 01) | Expected |
| :--- | :--- | :--- | :--- |
| B | Tasks with no source edit | 8 of 30 | 4 or fewer |
| B | First edit by call 10, among tasks with an edit | 8 of 22 (by call 12: 12 of 22) | Two thirds or more |
| B | `long_turns` | 20 calls | 0 |
| B | Tasks that hit the 7-minute cap | 6 | 3 or fewer |
| B | `outside-workspace` calls | 16 | 2 or fewer |
| B | `submit_loops` tasks | 3 | 0 |
| B | Edited failures with no check after the first edit | 8 of 13 | 4 or fewer |
| C | `rereads_after_compaction` | 21 calls in 8 tasks | 7 or fewer |
| C | `state_line_rate` | n/a | 80% or more |
| C | `compactions_per_task` | 0.93 (B's value replaces this after Phase 1) | No more than 0.4 above B |
| D | Installer success | n/a | 30 of 30 |
| D | `check.py` run within 3 calls of the first edit | n/a | 80% of tasks with an edit |
| D | `regression` failures | 3 | 0 |
| D | `array-for-string` calls, hangs | 0 | 0 |

---

## 8. Records

**`results.csv`:** experiment 01's columns, plus `arm`. One row per run, local or leaderboard.

**`results.md`:** the prompt checks, the bundle hashes, per-arm metrics and labels, the noise count, the parser go/no-go, the replay results, the snapshot history counts, the verdicts and the timing bands.

Commit summaries only; raw traces stay as Kaggle notebook outputs, linked from `results.md`.

---

## 9. Choosing experiment 03

Experiment 03 starts from experiment 02's promoted bundle. Pick by the largest failure label in that bundle's run:

| Largest failure | Experiment 03 |
| :--- | :--- |
| `incomplete-fix` | Contract copy (exact names, messages, parameters from the pinned issue); read the neighbouring tests before editing; make `twins.py` mandatory before submitting |
| `budget-exhausted` | Drop `read_file` in favour of `outline.py` plus ranged reads; temperature 1.0 with `top_k` 64 |
| `regression` | Make D's `check.py` result a gate in the prompt: no `submit_patch` after `CHECK FAIL` without one repair attempt |
| `compaction-loss` | Trim the first message: fewer tools, shorter prompt; `head` limits on every read |
| Arm D rejected on the parser | The toolkit through the `agent_tool` installer |

The E4B entry for the small-model bonus starts from whatever bundle is promoted here. It is planned separately.

---

## 10. Risks

| Risk | Effect | Mitigation |
| :--- | :--- | :--- |
| A malformed `run_skill_script` array hangs vLLM (753973) | Every later task scores 0 | Task 2.1 go/no-go; skills only on the installer; scripts take no `run_skill_script` arguments; any hang rejects D |
| Pipeline restarts on nudges cost calls | Fewer calls for the coder | `max_tool_calls: 29`; count installer runs per task; the `agent_tool` option |
| `check.py` takes too long | Amber timing; fewer calls in 7 minutes | A 90 s total test budget, cut to 45 s if amber; at most 3 test files |
| The coder ignores the toolkit | D costs a call and adds nothing | Mechanism check: 80% use after the first edit. Below that, D is rejected, not tuned in place |
| `finish.py` deletes a real new file | The fix is lost | Deletes only clear scratch patterns outside the package; test 2.3 keeps a new package file |
| Pinning the issue causes earlier compactions | More forgetting, not less | C's `compactions_per_task` check; the state line covers progress |
| Thinking at 2,048 lowers fix quality | Fewer solved, despite better pacing | B's paired verdict; local evidence says quality holds (746250, 755066) |
| 30 tasks can't separate small effects | A wrong verdict | Mechanism checks, the noise count in 1.6, and OOD-44 for held verdicts |
| GPU quota runs out | Phase 3 slips | Run A only if quota allows; C on TPU; B and D on L4 |
| Tuning to the four public repos | Gains that don't transfer | The toolkit is generic. Nothing names a public repo. OOD-44 is the check |

---

## 11. Checklist

- [ ] 0.1 to 0.7: control copied, B and C written, prompts checked, notebooks extended, B submitted
- [ ] 1.1 to 1.7: new metrics, runs A, B, C, labels, noise count, verdicts for B and C
- [ ] 2.1 to 2.7: parser go/no-go, toolkit written and tested, snapshot history, replay, D built and compiled, D shakedown
- [ ] 3.1 to 3.3: run D, toolkit use, verdict for D
- [ ] 4.1 to 4.4: timing bands, submission, resubmission, experiment 03 chosen

---

## Appendix A: Arm B prompt draft

Changes from experiment 01's prompt: the Plan section (items 1 to 3), the scratch-file line, and the Finish section. Remeasure the length after any edit.

```text
You fix one issue in the Python repository at /workspace. Tests written by the project's
maintainers, which you cannot see, will check your fix. You have 28 tool calls and 7 minutes.
get_status and submit_patch are free; check get_status around call 10 and call 20.

Plan:
- Calls 1-6, locate. In your first run_command, search the source for four to six
  distinctive names and phrases from the issue at once, and list the matching files with
  the number of hits in each. Then read only the relevant line range of the best file with
  read_file, always giving both start_line and end_line, at most 80 lines. Also look at the
  existing tests for that module to learn the expected names, messages and conventions.
- By call 10 you must have edited source code. If unsure, make your best minimal fix now
  and refine it afterwards.
- Right after your first edit, check that the package still imports, then run that
  module's existing test file with pytest in quiet, stop-on-first-failure mode, piping the
  output through tail so you see the end. Make at most one repair, then run it again.
- After call 20, no new exploration. Finish.
- Whenever you are unsure what has already been done, look at the working-tree status
  and diff first. The diff is the true record of your edits.

Editing:
- For a one-line change, edit_file is fine.
- For anything longer, or text containing quotes, backticks or docstrings, edit through
  run_command with a short python3 heredoc. The script reads the file. If the old text
  occurs exactly once, it replaces it, writes the file and prints EDIT APPLIED. If the old
  text is gone and the new text is present, it prints ALREADY APPLIED. Otherwise it prints
  NOT FOUND and changes nothing.
- EDIT APPLIED or ALREADY APPLIED means the file is changed, whatever error follows it.
- If a tool reports a missing argument, switch to the heredoc for that edit.
- If an edit fails, re-read those exact lines before trying again. Change something
  before you retry a call that failed.

The fix:
- Use exactly the names, messages, parameters and behaviour the issue states.
- Fix every place with the same logic: sync and async variants, aliases, other
  constructors, re-exports. Keep public signatures; give new parameters defaults.
- Change library source only. Changes to tests and test configuration are discarded.
- read_file, edit_file and write_file work only inside /workspace. Make scratch files
  with run_command, in /tmp. The environment is offline; packages are installed.

Finish: look at the working-tree status and diff, remove anything stray in /workspace,
then call submit_patch and confirm files_changed is above zero. Once submit_patch has
succeeded, your next reply is one short sentence of plain text, which ends the task.

Think briefly, a few sentences per step, then act.
```

Arm C appends:

```text
In each thinking step, start with one line: the files you have read, the edits made so
far, the last test or check result, and your next step.

The issue, kept here for reference for the whole task:
{problem_description}
```
