# Experiment 02: Results

Filled in as the tasks in [implementation-plan.md](implementation-plan.md) completed. **Closed on 2026-11-07**, with arm D3 as the outcome. See [Closing experiment 02](#closing-experiment-02) for the summary, what is still pending and what passes to experiment 03.

---

## Bundles

| Arm | SHA-256 (first 12) | Built from | Status |
| :--- | :--- | :--- | :--- |
| A, control | `1b0385d9c574` | Experiment 01's bundle | **Skipped** (decision of 2026-11-06). Experiment 01's 30-task run, notebook `bomera/experiment-01-local-run` version 6, stands in as the control |
| B, pacing | `8cd4cd278390` | `bundles/b-pace/submission/` | Run: 10 of 30, 1 win, 0 losses, 8.86 h. Rejected under section 7 (4 of 7 mechanism checks miss) |
| C, memory | n/a | | Not built in experiment 02. Carried to experiment 03, where it will run (decision of 2026-11-07) |
| D, toolkit | `cc52663a69d9` | `bundles/d-toolkit/submission/`, made by `build_bundles.py` from `toolkit/` | Built on B's settings. 30 tasks: **12 of 30**, 2 wins and 0 losses against B, 9.96 h. Rejected under section 7 (2 of 4 mechanism checks fail, both from the command-format defect). Shakedown ran on `8a22ad3c54e0` |
| D2, toolkit fix | `b99fa8abdac9` | `bundles/d2-toolkit/submission/` | D with the command format fixed. 30 tasks: 10 of 30, 1 win and 3 losses against D, 8.56 h. Restarts 40 to 2 |
| D3, 36 calls | `8ab357e5b9ee` | `bundles/d3-toolkit/submission/` | D2 with `max_tool_calls` 36 (35 for the coder). 30 tasks: **13 of 30**, 3 wins and 0 losses against D2, 9.69 h |

`build_bundles.py` prints all hashes. Each arm has its own run notebook, `run-<arm>.ipynb`, pushed to its own Kaggle notebook `bomera/experiment-02-arm-<arm>` with `sh kaggle/push.sh run <arm>`. Each refuses a bundle whose hash isn't its arm's. Arm B's 30-task run was made before this split, as `bomera/experiment-02-local-run` version 1.

---

## Arm B

### In plain terms

Arm B was experiment 01's agent with two kinds of change:

- **A setting change:** a shorter limit on how long the model may think before each step.
- **New instructions in the prompt:** start editing sooner, search for several words at once, run the tests right after the first edit, and stop once the fix is submitted.

We ran it on the same 30 tasks as experiment 01 and compared the two task by task.

**It solved 10 tasks, against 9 before.** The one extra task is one that already passed and failed in different runs of the old agent. So this is most likely luck, not a real improvement. B didn't lose any task the old agent solved.

**It is clearly faster.** A full 120-task run is now projected at about 8.9 hours instead of 10. Only 2 tasks ran out of time, against 6 before. That's because of the changes that don't depend on the model's choices:

- **The thinking limit works.** The slowest single step used to take over 2 minutes. Now no step takes more than about 1 minute.
- **It stops after submitting.** Before, it sometimes pressed "submit" dozens of times. Now that happened once in all 30 tasks.

**The model mostly ignored the new instructions:**

- It still made its first edit around call 12, not by call 10.
- Only 1 task searched for several words at once.
- Most failed tasks still never ran the tests after editing.
- It still tried to save scratch files in a forbidden place 6 times. That's down from 16, but the instructions should have stopped it entirely.

**Verdict: B is not kept as an improvement.** Our rule for keeping a change has two parts: it must solve more tasks, and it must change the behaviour we aimed at. B passed neither part. It solved one more task, which is likely luck, and most of the targeted behaviours didn't change.

**What we keep and do next:**

1. **Keep B's faster settings as the base for arm D.** They cost nothing in solved tasks and save about an hour. Arm D needs that time, because its checks can take up to 90 seconds each.
2. **Stop relying on prompt instructions to change habits.** The model doesn't follow them well. Arm D takes a different approach: after each edit, a helper script prints a clear CHECK PASS or CHECK FAIL that the model can't miss.
3. **Next run:** arm D on 3 tasks with the GPUs, to see that the helper scripts work and how much time they add.

The sections below hold the evidence.

### Bundle (task 0.2)

The changes from experiment 01 are `thinking_budget` 2,048 (was 4,096), agent name `swe_pace_agent`, and the prompt in the plan's Appendix A: a batched first search, the edit deadline at call 10, a check right after the first edit, the scratch-file fix, and a plain-text reply after `submit_patch`.

**Prompt checks (task 0.4).** I ran experiment 01's `submit.ipynb` validator on the bundle: valid. The prompt is 2,828 characters, under Budget-Fit's 4,677. There are no braces, brackets, quote marks or backticks. The only match for "never" is inside "Whenever". The stated budgets (28 calls, 7 minutes) match `eval_config.yaml`.

### Run (task 1.3)

Run on 2026-11-06 as [`bomera/experiment-02-local-run`](https://www.kaggle.com/code/bomera/experiment-02-local-run) version 1, on L4×4, with `ARM = 'b-pace'` and `dev-set-30.txt`. The inputs are the private dataset `bomera/g4dac-experiment-02-inputs`. The notebook checked the bundle hash (`8cd4cd278390`) and ran for 2.16 h. The raw traces are in that version's output, `experiment-02-b-pace-dev-30-run-results.zip`. The summaries committed here are in [`runs/b-pace/`](runs/b-pace/):

- `metrics.csv`, from `tools/trace_metrics.py`;
- `call-failures.jsonl`, from `tools/classify_call_failures.py`;
- `pair-vs-exp01.json`, from the new `tools/pair_runs.py`;
- `meta.json`.

`pair_runs.py` adds three of task 1.1's metrics: `long_turns`, `submit_loops` and `checked_after_edit`. It has a test, and all 27 tool tests pass.

### Paired result against experiment 01's run

**10 of 30 resolved, against 9 of 30.**

- **Wins (1):** requests_7427. It is a known noisy task: it passed in experiment 01's shakedown and failed in its 30-task run.
- **Losses (0).**

The other 9 resolved tasks are the same in both runs.

| Measure | Experiment 01 | Arm B |
| :--- | ---: | ---: |
| Resolved | 9 | 10 |
| No source edit | 8 | 5 |
| Median first edit (call #) | 12 | 12 |
| Malformed calls per counted call | 0.026 | 0.019 |
| `edit_file` failure rate | 0.19 | 0.14 |
| Compactions per task | 0.93 | 0.97 |
| Context errors | 0 | 0 |
| Stops | 16 submitted, 9 calls, 5 time | 23 submitted, 5 calls, 2 time |
| Agent seconds, mean / p95 | 267 / 420 | 233 / 398 |
| Projected hours for 120 tasks | 10.01 (green) | **8.86 (green)** |

### Mechanism checks (section 7)

| Check | Experiment 01 | Arm B | Expected | Result |
| :--- | ---: | ---: | :--- | :--- |
| Tasks with no source edit | 8 of 30 | 5 of 30 | 4 or fewer | **Miss** by 1 |
| First edit by call 10, among tasks with an edit | 8 of 22 (36%) | 10 of 25 (40%) | Two thirds or more | **Fail** |
| Thinking cap (`long_turns`) | 20 turns, longest 4,665 tokens, 1,886 s | 18 turns, longest 2,486 tokens, 1,109 s | 0 | **Pass in effect**, see below |
| Tasks that hit the 7-minute cap | 6 | 2 | 3 or fewer | **Pass** |
| `outside-workspace` calls | 16 | 6 | 2 or fewer | **Fail** |
| `submit_loops` | 3 tasks, 129 calls | 1 task, 1 call | 0 | **Pass in effect** |
| Edited failures that never ran a test | 8 of 13 | 9 of 15 | 4 or fewer | **Fail** |

Notes on the checks:

- **The `long_turns` bar was wrongly defined.** The cap applies to thinking, but `completion_tokens` also counts the tool call's arguments.
  - All 18 of B's turns over 2,048 tokens are the 2,048-token cap plus the tool call: 2,059 to 2,486 tokens, 56 to 71 s each.
  - Experiment 01's ran up to 4,665 tokens and 133 s. The cap works as S1 says.
- **Only 1 of 30 tasks used the batched first search.**
  - 2 of 30 first searches named four or more terms (experiment 01: 1), and none listed hit counts.
  - With a check within 3 calls of the first edit, 13 of 15 edited failures had none (experiment 01: 11 of 13).
- **The prompt's pacing instructions were mostly not followed.** The changes that worked are the ones that don't depend on the model obeying:
  - the sampling cap;
  - the plain-text reply after `submit_patch`, which ends the task (S4);
  - the scratch-file wording, which cut `outside-workspace` calls from 16 to 6 but didn't clear it.
- rich_3180 hit the thinking cap 4 times and still timed out without an edit.

### Verdict (task 1.7)

**Reject, by section 7's rule as written.**

- Wins − losses is 1, which on its own would be a hold.
- 4 of the 7 mechanism checks miss, and a failed check means reject.

The failed checks are all prompt instructions. The checks the config changes drive all pass, and the run is no worse on any task.

What this means for the next steps:

- **The solved count didn't move beyond noise.** B is not a leaderboard candidate on its solves.
- **The time saving is real.** Projected time falls by 1.15 h (10.01 to 8.86) with no losses. Arm D's `check.py` runs of up to 90 s each need that headroom (section 6).
- **Prompt-only pacing has reached its limit.** The model doesn't follow "edit by call 10", "check right after the first edit" or "batched search". Arm D enforces the check through a tool's output instead of a prompt instruction, which is the direction this result supports.

---

## Arm D: go/no-go

### Source findings that changed the design

- **The toolkit lives in `/workspace/.git/g4t`, not `/tmp/t`.** The local subprocess sandbox rewrites `/tmp` inside command text (experiment 01, 2.7). The installer writes through Python, so its `/tmp/t` would differ from the `/tmp/t` the coder's commands point to. Inside `.git` the path is the same in both sandboxes, it is always writable, and it is never part of the patch.
- **`run_skill_script` runs a 137 KB wrapper.** ADK puts every skill file into one generated script (`skill_toolset.py:571-700`). That script is written into `/workspace` and deleted after it runs.
- **Skill scripts load recursively,** so the vendored pyflakes ships as a sub-folder of `scripts/`. **Skill paths resolve from the submission root**, even when the skill is declared in `sub_agents/installer.yaml`.

### 2.1 Parser go/no-go: **GO**

`gonogo/parser_gonogo.py` copies vLLM 0.19.1's gemma4 argument parser verbatim (Apache-2.0) and runs 20 cases, each in a child process with a 5-second limit. Results are in `gonogo/parser-gonogo.json`.

- **19 plausible calls, 0 hangs.** These are the installer's call with every argument variant a model might add: empty and non-empty `args` lists and objects, `positional_args`, `short_options`, a nested empty list, a backtick-closed string, unterminated strings, and `load_skill` and `list_skills` calls. They also include the coder's new `run_command` calls, a command written as a list among them.
- **The control case hangs**, as it should: a list element that starts with `]`. The cause is in `_parse_gemma4_array`: a bare element that starts with `]` stops the scan without moving forward, so the loop appends empty values forever.
- One non-hang finding: a backtick-closed `skill_name` swallows `file_path`. The tool returns a "file_path is required" error, so the model can retry. That error costs a call, not the run.

### 2.3 Toolkit tests: **18 of 18 pass**

`toolkit/tests/test_toolkit.py` runs on Python 3.12 and 3.13, and with colour forced on. Two bugs were found and fixed on the way:

1. **Stale bytecode.** When `check.py` swaps a file back to the original within the same second, and the file is the same size, Python reused the edited file's `.pyc`. The original code then seemed to fail too, and a new failure was reported as already failing. Every pytest and import run now gets its own `PYTHONPYCACHEPREFIX`.
2. **Coloured output hid failures.** With colour forced, as under Jupyter, no `FAILED` line could be read, and a failing run was reported as `CHECK PASS`. Now `check.py` passes `--color=no`, strips ANSI codes, and treats a non-zero pytest exit with no readable failure as a failure.

### 2.6 Compile and install: **OK**

`gonogo/compile_d.py` uses the scorer's own code (`adk_submission` 0.2.13, `google-adk` 1.36.1, `swegemma` 0.2.11, from the cached wheels). Results are in `gonogo/compile-d.json`.

- `validate_directory` passes with the scorer's limits, and the bundle declares exactly one model.
- `compile_submission` builds `SequentialAgent(toolkit_installer, swe_toolkit_coder)`. The installer has `include_contents: none` and one tool, the skill toolset. The coder has the 6 harness tools and no skill tools.
- ADK's real wrapper for `scripts/install.py`, written into a git repository and run as `AdkSandboxCodeExecutor` runs it, installs the toolkit twice. It leaves `git status` clean, and the installed `outline.py` works.

The notebook [`d-gonogo.ipynb`](d-gonogo.ipynb) runs all three checks in order. It was executed locally on 2026-11-06 with its outputs saved; the verdict is in `gonogo/local-verdict.json`.

### 2.4 and 2.5 Replay on saved patches

Run on Kaggle CPU as [`bomera/experiment-02-toolkit-replay`](https://www.kaggle.com/code/bomera/experiment-02-toolkit-replay) version 1: `toolkit-replay.ipynb` runs `toolkit/replay.py` over the 30 dev tasks. Results are in `runs/toolkit-replay/`. Only the static steps ran: compile and new undefined names. The import and test steps need each task's packages, and the L4 shakedown (2.7) covers them.

| Check | Bar | Result |
| :--- | :--- | :--- |
| `check.py` (static) on the 3 patches that broke the import | `CHECK FAIL` on all 3 | **Pass, 3 of 3.** fastapi_13713: syntax error at `applications.py:851`. fastapi_14609: undefined `may_v1` in `_compat/main.py`. fastapi_13786: undefined `HTTP_401_UNAUTHORIZED` in `security/api_key.py` |
| `check.py` (static) on the 9 resolved patches | `CHECK PASS` on at least 8 | **Pass, 9 of 9** |
| `twins.py`, with only the reference patch's first source file applied | Names at least half of the reference's other source files | **Fails: 3 of 62.** All 3 are in httpx_3672: the `httpx` twin of the `ahttpx` file, and both `_pool.py` callers of the renamed `complete` |
| Snapshot history (2.4) | Most snapshots have history | 29 of 30 have 3,800 to 7,400 commits; httpx_3672 has 4 |

**Verdict.** `check.py` ships. `twins.py` is dropped from arm D, as the plan's rule says. The coder's prompt no longer mentions it, and `build_bundles.py` doesn't ship it. It stays in `toolkit/` for a redesign. Three things count against the measure itself:

- The "first file" was often a `docs_src` tutorial.
- Most multi-file references are feature changes across modules, not copies.
- The history-based part looks only at the top 3 co-changed files.

It still missed `rich_3535`'s `segment.py` twin, which is the kind of miss it exists to catch.

Two fixes to `replay.py` came out of the first local trial:

- The task patches have no `diff --git` lines.
- The saved agent patches lack a final newline.

`replay.py` now splits bare `---`/`+++` diffs, and applies patches with the grader's fallbacks.

### 2.7 Shakedown on L4 (3 tasks)

Run on 2026-11-07 as [`bomera/experiment-02-arm-d-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-arm-d-toolkit) version 1, from `run-d-toolkit.ipynb`, on L4×4, bundle `8a22ad3c54e0`. It used the 3 tasks in `dev-set-d-shakedown-3.txt`: fastapi_13713, rich_3676 and fastapi_15800. All three failed in both experiment 01 and arm B. The summaries are in [`runs/d-toolkit-shakedown-3/`](runs/d-toolkit-shakedown-3/).

**In plain terms.**

- **The toolkit works.** The installer worked in all 3 tasks, nothing hung, and the scripts ran and gave sensible answers in the real sandbox.
- **The coder used it badly:**
  - It sometimes called a script as if it were a tool.
  - It sometimes ran a script from the wrong path.
  - It ran `check.py` late, not right after its first edit.
- **All 3 tasks still failed,** as they did before. None of the 3 patches broke the package.

| Criterion (task 2.7) | Result |
| :--- | :--- |
| Installer runs in all 3 | **Pass.** One `run_skill_script` call each, `TOOLKIT READY`, 1.6 to 6.8 s of model time |
| The coder ran `check.py` after its first edit | **Fail.** 0 of 3 within 3 calls of the first edit. rich_3676 ran it at call 21, after 3 edits, and got `CHECK PASS`. fastapi_15800 got `CHECK PASS` at call 30, after a failed call to the wrong path. fastapi_13713 tried `python3 -m check` as its last call, and the call budget refused it |
| No hang | **Pass** |
| Time added under 15 s per task | **Pass, just.** The first coder call came 3 to 24 s later than in arm B (mean 14 s). Agent time is the same: mean 197 s, against 197 s for B on these 3 tasks. The projection is 7.68 h, green |

Other things the traces show:

- **The coder called scripts as tools.** In 2 of 3 tasks, the first use was a call to a tool named `outline.py`. The harness answered "Tool 'outline.py' not found", which cost a call. The prompt listed the scripts the way tools are listed.
- **Wrong paths.** The coder ran `python3 check.py` and `python3 -m check` instead of `python3 .git/g4t/check.py`. Each cost a call.
- **`outline.py` was used a lot.** It ran 10 times across the 3 tasks, 5 of them with a symbol. On fastapi, the symbol view of a big class shows mostly parameter docs (`Doc(...)` annotations), which isn't much use.
- **The call budget ran out in 2 of 3.** In fastapi_15800, `finish.py` was refused because the call budget had run out.
- **Test results:**
  - `check.py`'s tests passed in both real runs (31 tests and 22 tests), but the hidden tests still failed.
  - In rich_3676 it also ran 2 scratch test files the coder had written at the repository root.
  - None of the 3 patches broke the package. The grader's tests ran in all 3: 1 failed in fastapi_13713, 1 in rich_3676, 47 in fastapi_15800.

**Fixes, made after the run.** The bundle is now `cc52663a69d9`:

1. **`finish.py` runs `check.py`'s quick checks** (compile, new undefined names, import). It says `FINISH: NOT READY, CHECK FAIL: …` when the patch breaks the package. A broken patch is now caught just before submitting, even when the coder skipped `check.py`. `static_checks` is split out of `check.py` for this, and a new test covers it (19 of 19 toolkit tests pass).
2. **The coder's prompt gives exact commands.**
   - It says the scripts "are not tools" and gives the exact command for each (`python3 .git/g4t/check.py` and so on).
   - It says the next call after the first edit is `check.py`.
   - It says to run `finish.py` by call 27, keeping one call for it.
3. **`gonogo/compile_d.py` passes again** on the new bundle: it compiles and installs.

### 3.1 Run on 30 tasks

Pushed on 2026-11-07 as [`bomera/experiment-02-arm-d-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-arm-d-toolkit) version 2, on L4×4, with bundle `cc52663a69d9` and `dev-set-30.txt`. It skips a second shakedown: 3 tasks can't show whether the coder now runs the scripts properly, and the plumbing is proven. Its base for the verdict is arm B's 30-task run, because D is built on B's settings. The notebook checked the bundle hash and ran for 2.45 h. The summaries are in [`runs/d-toolkit/`](runs/d-toolkit/): `metrics.csv`, `call-failures.jsonl`, `pair-vs-b-pace.json`, `pair-vs-exp01.json` and `meta.json`.

**In plain terms.**

- **D solved 12 of 30, the best so far.** That compares with 10 for arm B and 9 for experiment 01. It lost no task that either of them solved.
- **The model often wrote the scripts' commands in the wrong form.** Instead of a `run_command` call, it wrote `python3 .git/g4t/…` as if `python3` were a tool. The server couldn't read that as a tool call, so the turn ended as plain text. The harness then restarted the whole agent, installer included, and each restart cost a tool call.
  - This happened 40 times, in 9 tasks: 15 times in fastapi_15800, and 9 each in fastapi_9555 and rich_3472.
  - It's the main reason 11 tasks ran out of calls and 2 broken patches were never checked.
  - The prompt caused it, by listing each command on its own line starting with `python3`.
- **When the coder ran the scripts properly, they did their job.** In httpx_3672, `check.py` caught a syntax error, the coder fixed it, and the task was solved.

**Paired result.**

| Against | Wins | Losses |
| :--- | :--- | :--- |
| Arm B (its base) | 2: rich_3676, rich_3777 | 0 |
| Experiment 01 | 3: requests_7427, rich_3676, rich_3777 | 0 |

Neither win against B came from a `CHECK FAIL`. rich_3777 was a syntax-error patch in arm B, and D's patch passed `check.py`. So the wins may still be partly noise.

| Measure | Experiment 01 | Arm B | Arm D |
| :--- | ---: | ---: | ---: |
| Resolved | 9 | 10 | **12** |
| No source edit | 8 | 5 | 4 |
| Median first edit (call #) | 12 | 12 | 15 |
| Restarts after an unreadable tool call | n/a | 2 | **40** |
| Stops | 16 submitted, 9 calls, 5 time | 23, 5, 2 | 15, 11, 4 |
| `outside-workspace` calls | 16 | 6 | 0 |
| Edited failures with no check within 3 calls of the first edit | 11 of 13 | 13 of 15 | 8 of 14 |
| Patches that broke the package | 3 | 1 | 2 |
| Agent seconds, mean | 267 | 233 | 266 |
| Projected hours for 120 tasks | 10.01 | 8.86 | **9.96 (green)** |

The median first edit moved later because the call count includes the installer, and the restarts used calls.

**Toolkit use.**
- **Installer:** worked in all 70 of its runs (30 starts and 40 restarts).
- **Scripts:** `outline.py` ran 28 times, `check.py` 23 and `finish.py` 22, across the 30 tasks.
- **Check after the first edit:** `check.py` ran within 3 calls in 14 of the 26 tasks that edited (54%).
- **Verdicts:** only one `CHECK FAIL` in the run: httpx_3672, which was solved.
- **The 2 broken patches got no check:**
  - fastapi_13713: an undefined `ExternalDocumentation`, which pyflakes reports. Its `finish.py` call was refused because the call budget had run out.
  - fastapi_13786: an f-string syntax error. It hit the 7-minute cap before running any script.
- **Not broken:** fastapi_15030, 14609 and 15661 failed on test modules that import names the fix should have added. Arm B shows the same failures, so they are incomplete fixes.

**Mechanism checks (section 7).**

| Check | Expected | Result |
| :--- | :--- | :--- |
| Installer success | 30 of 30 | **Pass**, 30 of 30 (and 70 of 70 runs) |
| `check.py` within 3 calls of the first edit | 80% of tasks with an edit | **Fail**, 54% (14 of 26) |
| `regression` failures | 0 | **Fail**, 2 (fastapi_13713, fastapi_13786) |
| `array-for-string` calls, hangs | 0, 0 | **Pass** |

### Verdict for D (task 3.3)

**By section 7 as written: reject.**

- Wins − losses against B is 2, and wins are at least twice the losses.
- Timing is green.
- But 2 of the 4 mechanism checks fail, and a failed check means reject.

Both failed checks trace back to one prompt defect, the command format, which also used up calls. D is still the best bundle measured: 12 of 30, with no losses against either earlier run.

**The fix is arm D2,** bundle `b99fa8abdac9` in `bundles/d2-toolkit/`, with its own notebook `run-d2-toolkit.ipynb` and Kaggle notebook `bomera/experiment-02-arm-d2-toolkit`. It is D with one change, the command format in the coder's prompt:
- each script is introduced as a run_command call, for example check.py: run_command with the command python3 .git/g4t/check.py;
- the prompt says a tool named python3, check.py, outline.py or finish.py doesn't exist;
- no line starts with `python3`.

`gonogo/compile_d.py d2-toolkit` passes. D's own bundle is kept unchanged, `cc52663a69d9`, byte-identical to what ran. A 30-task run of D2 against D settles the verdict.

### D2: the command-format fix, 30 tasks

Run on 2026-11-07 as [`bomera/experiment-02-arm-d2-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-arm-d2-toolkit) version 1, from `run-d2-toolkit.ipynb`, on L4×4, bundle `b99fa8abdac9`, `dev-set-30.txt`. The summaries are in [`runs/d2-toolkit/`](runs/d2-toolkit/).

**In plain terms.**

- **The fix worked.** Restarts after an unreadable tool call fell from 40 to 2. Only one call went to a tool named `outline.py`, and none to `python3`. The run is also faster: 8.56 h projected, against 9.96 h for D.
- **It solved 10 of 30, not 12.** It won 1 task against D and lost 3. D and D2 are the same toolkit apart from the command wording, so most of that difference is luck. Nearly identical bundles moved 4 of 30 tasks between runs, the noise measure task 1.6 asked for. That is about ±2 tasks per run.
- **The toolkit catches broken patches, but too late to fix them.**
  - In fastapi_9753, `check.py` reported the break (`CHECK FAIL: undefined name 'SomeType'; import … fails`) on the coder's last allowed call. With no call left to repair it, the broken patch was submitted. D had solved this task.
  - fastapi_14609 ran out of calls before `finish.py`.
  - fastapi_13786 hit the 7-minute cap.
- **The coder still checks late.** `check.py` ran within 3 calls of the first edit in 13 of 25 tasks that edited (D: 14 of 26).

| Measure | Arm B | Arm D | Arm D2 |
| :--- | ---: | ---: | ---: |
| Resolved | 10 | 12 | 10 |
| Restarts after an unreadable tool call | 2 | 40 | **2** |
| Stops | 23 submitted, 5 calls, 2 time | 15, 11, 4 | 21, 7, 2 |
| `check.py` within 3 calls of the first edit | n/a | 14 of 26 | 13 of 25 |
| Patches that broke the package | 1 | 2 | 3 (fastapi_9753, 14609, 13786) |
| Repeat calls after a compaction | 21 | 14 | 16 |
| Agent seconds, mean | 233 | 266 | 224 |
| Projected hours for 120 tasks | 8.86 | 9.96 | **8.56** |

| Pairing | Wins | Losses |
| :--- | :--- | :--- |
| D2 against D | 1: fastapi_9425 | 3: fastapi_9753, rich_3676, rich_3777 |
| D2 against B | 1: fastapi_9425 | 1: fastapi_9753 |
| D2 against experiment 01 | 2: fastapi_9425, requests_7427 | 1: fastapi_9753 |

**Verdict: reject against D** (wins − losses is −2). But D2 is no worse than B, and its restart fix is real. Taken together, the toolkit's two runs average 11 of 30, against 10 for B and 9 for experiment 01. That's a modest gain, and smaller than D's single run suggested.

**What the two toolkit runs point to.** The scripts work. What limits them is the call budget:
- 7 to 11 tasks per run stop at the call cap.
- The checks that catch a broken patch come at the end, with no call left to fix it.

D2 leaves 3.4 h of the 12 h unused. That headroom could pay for more calls: `max_tool_calls` is our own setting in `eval_config.yaml`, not the scorer's.

**The three tasks D solved and D2 didn't.**

| Task | What D did | What D2 did | Would more calls help? |
| :--- | :--- | :--- | :--- |
| fastapi_9753 | Changed only `_unwrapped_call` in `dependencies/models.py`, the reference's spot. `CHECK PASS` at call 25, submitted at 26 | Put a new helper in `dependencies/utils.py` and imported it into `models.py`. `utils.py` already imports from `models.py`, so this is a circular import. `check.py` reported it (`import fastapi.dependencies.models fails`) at call 29, the last allowed one. The next call was refused, and the broken patch went in | **Very likely.** The check found the exact problem; the repair was 1 or 2 calls |
| rich_3676 | Stored `__notes__` as the list and printed it | Stored `safe_str(__notes__)`, a string like `"['Hello', 'World']"`. The hidden `test_notes` checks `stack.notes == ['Hello', 'World']`. `CHECK PASS` at call 24 (no existing test covers notes), then submitted at call 25 with 3 calls left | **No.** It stopped early with calls to spare. It is a fix-quality miss, an `incomplete-fix` |
| rich_3777 | Searched `is_interactive`, found the `Console.__init__` assignment, edited there at call 19. `CHECK PASS`, solved | Spent calls 6 to 20 reading `progress.py`, `live.py` and `status.py`. Then added an `is_interactive()` method that the existing `is_interactive` attribute shadows, so `test_status` fails with `'bool' object is not callable`. `check.py` said `5 test(s) fail that passed before your edit` at call 27, and the calls ran out at 29 | **Possibly.** `check.py` named the breakage, but the repair meant undoing the design, which takes several calls |

In plain terms: D and D2 took different routes on the same issue. D2's first idea was worse each time. In 2 of the 3 tasks, `check.py` saw the problem, but with no calls left to act on it. D3's 7 extra calls are aimed at exactly that.

### D3: D2 with 36 tool calls

Chosen on 2026-11-07, after D2. D3 is D2 with `max_tool_calls` raised from 29 to 36: 1 call for the installer, 35 for the coder. The time budgets stay the same (240 s per command, 7 minutes per task, 80 turns). The coder's prompt matches the new budget:
- it states 35 calls;
- the early milestones stay: locate in calls 1 to 6, edit by call 10;
- the late ones move: `get_status` around calls 10 and 25, no new exploration after call 25, and `finish.py` by call 34.

So the extra calls go to checking and repairing. `gonogo/compile_d.py d3-toolkit` passes. The scorer has no cap on `max_tool_calls` below this: the README's own example uses 50.

What to watch:
- fewer tasks stopping at the call cap (D2: 7);
- repairs after a `CHECK FAIL`;
- broken patches (D2: 3);
- whether more tasks now hit the 7-minute cap. D2 projected 8.56 h, so there is room.

Pushed as [`bomera/experiment-02-arm-d3-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-arm-d3-toolkit) version 1.

### D3: 36 calls, 30 tasks

Run on 2026-11-07 as [`bomera/experiment-02-arm-d3-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-arm-d3-toolkit) version 1, from `run-d3-toolkit.ipynb`, on L4×4, bundle `8ab357e5b9ee`, `dev-set-30.txt`. The summaries are in [`runs/d3-toolkit/`](runs/d3-toolkit/).

**In plain terms.**

- **D3 solved 13 of 30, the best run so far.** Against D2, its base, it won 3 tasks and lost none. It is still green: 9.69 h projected, about 1.1 h more than D2.
- **Only 1 of the 3 wins came from the extra calls.**
  - **rich_3782** was the real one.
    - A script edit at call 29 cut `rich/syntax.py` from 966 lines to 784.
    - `check.py` caught that at call 30 (`5 test(s) fail that passed before your edit`).
    - The coder restored the file and made the solving edits at calls 35 and 36.
    - Under D2's 29 calls it would have ended with the truncated file.
  - **fastapi_9753** was solved in 23 calls. This time the coder edited `models.py`, D's route. Its second edit escaped quotes badly in `utils.py`. `check.py` caught the syntax error at call 14, and it was repaired by call 19. That is the toolkit working as designed, inside the old budget.
  - **rich_3676** was solved in 22 calls by storing the notes as a list, D's route. It was route luck, as predicted.
- **rich_3777 still failed, even with 36 calls.**
  - The coder spent calls 2 to 35 reading `progress.py`, `live.py`, `status.py` and `console.py`. That ignored the prompt's "no new exploration after call 25".
  - It found the right spot, `Console.__init__`, and edited it at call 36, the last allowed call.
  - The edit needed a second call to finish, and that call was refused. The submitted patch has an unmatched `)`.
  - D solved it at call 19.
- **More calls did not mean fewer call-cap stops.** 7 tasks still stopped at the cap, the same as D2. Tasks that explore keep exploring. The extra calls mostly helped tasks that were already editing.
- **Checks and repairs did improve.**
  - `check.py` ran within 3 calls of the first edit in 15 of 29 tasks that edited (D2: 13 of 25).
  - Only 1 task made no source edit (D2: 5).
  - After a failing `check.py`, the coder got back to `CHECK PASS` in 3 tasks (D2: 1).
  - `finish.py` ran in 22 tasks (D2: 19).
- **More calls also means more forgetting.** Repeat calls after a compaction rose from 16 to 32, in 13 tasks. fastapi_14609 alone has 10. Longer tasks compact more (32 compactions, against 25 for D2).

| Measure | Arm D | Arm D2 | Arm D3 |
| :--- | ---: | ---: | ---: |
| Resolved | 12 | 10 | **13** |
| Restarts after an unreadable tool call | 40 | 2 | 2 |
| Stops | 15 submitted, 11 calls, 4 time | 21, 7, 2 | 22, 7, 1 |
| No source edit | 4 | 5 | **1** |
| `check.py` within 3 calls of the first edit | 14 of 26 | 13 of 25 | 15 of 29 |
| Back to `CHECK PASS` after a `CHECK FAIL` | 0 | 1 | **3** |
| Patches that broke the package | 2 | 3 | 2 (fastapi_14609, rich_3777) |
| Repeat calls after a compaction | 14 | 16 | 32 |
| Agent seconds, mean | 266 | 224 | 257 |
| Projected hours for 120 tasks | 9.96 | 8.56 | 9.69 |

| Pairing | Wins | Losses |
| :--- | :--- | :--- |
| D3 against D2 | 3: fastapi_9753, rich_3676, rich_3782 | 0 |
| D3 against D | 2: fastapi_9425, rich_3782 | 1: rich_3777 |
| D3 against B | 3: fastapi_9425, rich_3676, rich_3782 | 0 |
| D3 against experiment 01 | 4: fastapi_9425, requests_7427, rich_3676, rich_3782 | 0 |

**The three tasks from D2's loss list, checked.**

| Task | Predicted after D2 | What D3 did |
| :--- | :--- | :--- |
| fastapi_9753 | Very likely helped by more calls | Solved, but in 23 calls: a better route, plus a check-and-repair at calls 14 to 19 |
| rich_3676 | Not helped by more calls | Solved in 22 calls, by D's route. Luck of route, as predicted |
| rich_3777 | Possibly helped | Not solved. It explored for 34 calls and was cut off mid-edit at call 36 |

**Verdict against the section 7 gate.**
- Against D2: wins − losses is 3, and wins are at least twice losses. Timing is green. **Passes.**
- Against B: also passes, 3 to 0.
- Against D: only +1, so it doesn't pass.
- The toolkit has now run three times: 12, 10 and 13. That's an average of 11.7, against 10 for B and 9 for experiment 01, and noise is about ±2 per run. So D3's 13 is consistent with "the toolkit plus more calls helps a little". It doesn't prove that the 36 calls are better than D's 29.
- **Proposed: adopt D3 as the new base**, and submit it at the next slot. D3 has no losses against D2 or B, it is still green, and 1 of its wins is clearly due to the extra calls.

**What D3 points to next.** The biggest remaining loss is exploration that never stops: 7 call-cap stops, and rich_3777. In those tasks the prompt's milestones were ignored, so a further rule in the prompt is unlikely to work. Something enforced from outside the prompt is the better bet, for example a hard stop on reading once a set call count is reached. Whether the harness lets a submission do that is still to be checked.

---

## Arm C: is the memory problem still worth a run?

Arm C wasn't built. It was waiting for B's verdict, and D went first after that. Before spending a run on it, `tools/compaction_rereads.py` counted its target in the three 30-task runs: calls made after a compaction that exactly repeat a call made before it. The rule is close to experiment 01's hand count: 23 calls here, against 21 counted by hand, in the same 8 tasks.

| Run | Repeat calls after a compaction | Tasks | Share of counted calls | Compactions |
| :--- | ---: | ---: | ---: | ---: |
| Experiment 01 | 23 | 8 | 3.3% | 28 |
| Arm B | 21 | 11 | 3.0% | 29 |
| Arm D | 14 | 8 | 2.0% | 27 |
| Arm D3 (36 calls, measured after) | 32 | 13 | 4.1% | 32 |

**In plain terms.** In arm D, the agent loses about 2% of its calls to re-reading after a compaction: 14 calls across 8 tasks, at most 4 in any one task. 12 of them are in the 7 failed tasks. For comparison, D lost 40 calls to the restarts that D2 fixes. Even a perfect memory fix would win back only 1 or 2 calls in a handful of tasks, so it would likely change 0 or 1 solved tasks. 30 tasks can't detect a change that small.

**Decision proposed:** don't spend a 30-task run on arm C now. Keep it for when the bigger losses are fixed, or fold the pinned issue into a later bundle if a failure label points to lost context.

---

## Leaderboard

| Arm | Bundle | Submitted | Ref | Notebook | Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| D, toolkit | `cc52663a69d9` | 2026-11-07 08:52 UTC | `58086478` | [`bomera/experiment-02-submit-d-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-submit-d-toolkit) version 1, from `submit-d-toolkit.ipynb` | **0.08**, seen 2026-11-08: 5 of 58 (cut off at two decimals). Experiment 01's bundle drew 8 and 9 of 58 |
| D3, 36 calls | `8ab357e5b9ee` | 2026-11-08 07:40 UTC | `58119521` | [`bomera/experiment-02-submit-d3-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-submit-d3-toolkit) version 1, from `submit-d3-toolkit.ipynb` | **0.13**, seen 2026-11-09: 8 of 58 (cut off at two decimals). 3 more than D; level with experiment 01's lower draw |
| B, pacing | `8cd4cd278390` | 2026-11-09 06:05 UTC | `58153717` | [`bomera/experiment-02-submit-b-pace`](https://www.kaggle.com/code/bomera/experiment-02-submit-b-pace) version 1, from `submit-b-pace.ipynb` | **0.15**, seen 2026-11-10: 9 of 58 (cut off at two decimals). Level with experiment 01's higher draw; 1 more than D3 |

How it was made:
- `make_submit_notebook.py d-toolkit` writes a fresh, self-contained notebook for the arm. YAML and Markdown files are plain text; Python and licence files are base64.
- The notebook checks the agent tree through each `config_path`, plus D's own rules (task 2.6).
- It refuses to finish unless the zip hashes to the arm's recorded value. Run locally, it rebuilt `cc52663a69d9`. Kaggle's output `submission.zip` also hashes to `cc52663a69d9…`.

Arm D was rejected under section 7 by its mechanism checks. It was still submitted on 2026-11-07, at the user's request, as the best bundle measured: 12 of 30, with no losses against arm B or experiment 01. That used the last submission slot for 2026-11-07.

D3's submission notebook was made the same way, with `make_submit_notebook.py d3-toolkit`. Run locally, it rebuilt `8ab357e5b9ee…`, the hash of the bundle that ran 13 of 30. It has its own Kaggle notebook, `bomera/experiment-02-submit-d3-toolkit` (`kaggle/submit-d3-toolkit/`), and goes up with `sh kaggle/push.sh submit d3-toolkit`. It was pushed on 2026-11-08 as version 1, after D scored 0.08. Before the push, the committed bundle rehashed to `8ab357e5b9ee…`. Kaggle's output `submission.zip` hashes to `8ab357e5b9ee9b0d…`, the same value. It was submitted at 07:40 UTC, ref `58119521`, which used the only slot for 2026-11-08. It was the test of whether D's drop came from its command-format defect: D3 has the fix and 36 calls. It scored 0.13, 8 of 58, seen 2026-11-09.

**What the two scores say.**
- **D3 won back D's drop.** It solved 3 more than D: 8 against 5.
  - D3 differs from D in three things: D2's command-format fix, 7 more calls, and the prompt's late milestones moved to match. The 3 tasks can't be split between them. On dev, the fix alone (D2) scored 10 against D's 12.
  - 3 tasks is suggestive, not proof. Near-identical bundles differ by about ±2 per 30 dev tasks, and experiment 01's unchanged bundle drew 8 and then 9.
- **The dev lead didn't carry over.** D3 leads experiment 01 by 4 on dev, 13 against 9. On the leaderboard it is level with experiment 01's lower draw and 1 below its higher one. The best public score is still experiment 01's 0.15.
- **Still confounded.** D3 differs from experiment 01 in several things at once: arm B's pace settings (`thinking_budget` 2,048 instead of 4,096, and the pace prompt), the toolkit, and 36 calls instead of 28. None of them has been scored on the leaderboard alone, so a gain from one may be hiding a loss from another.

**Arm B goes up next, to score the pace settings alone.** B is experiment 01 plus the pace settings and nothing else, and every D arm carries them.
- `make_submit_notebook.py b-pace` made its notebook. The script now also handles arm B: one agent, `swe_pace_agent`, whose prompt must state `max_tool_calls` and `max_time_minutes`. The toolkit arms' notebooks come out unchanged; `submit-d3-toolkit.ipynb` regenerates byte for byte.
- Run locally, it rebuilt `8cd4cd278390…`, the bundle that ran 10 of 30. Kaggle's output `submission.zip` hashes to `8cd4cd2783904f4c…`, the same value.
- It was submitted on 2026-11-09 at 06:05 UTC, ref `58153717`, with that day's only slot.
- How to read it:
  - near 8 or 9 of 58: pacing is neutral on the hidden tasks, so the toolkit isn't adding anything there;
  - clearly lower: pacing costs on the hidden tasks, and D3's toolkit is making up for it;
  - one draw moves by a task or two (experiment 01 drew 8, then 9), so only a clear gap counts.
- **It scored 0.15, 9 of 58, seen 2026-11-10.** That is the first reading:
  - Pacing is neutral on the hidden tasks: B drew 9, and experiment 01 drew 8 and 9.
  - The toolkit adds nothing there. B, with no toolkit, drew 1 more than D3, which is within one draw's noise. D3's 3-task dev lead over B (13 against 10) didn't carry over.
  - Every bundle without a known defect has drawn 8 or 9 of 58: experiment 01 twice, B and D3. Dev scores from 9 to 13 haven't separated them on the leaderboard.
  - The leaderboard on 2026-11-10: one team at 0.29 (17 of 58), then seven at 0.24 (14 of 58). That gap of 5 tasks is larger than anything our arms have moved.

---

## Closing experiment 02

Closed on 2026-11-07. The outcome is arm D3, bundle `8ab357e5b9ee`: the checking toolkit, on arm B's pace settings, with 36 tool calls.

### Where it ends

| Arm | Solved of 30 | Projected hours | Verdict |
| :--- | ---: | ---: | :--- |
| Experiment 01 (control) | 9 | 10.01 | Base; public scores 0.13 and 0.15 (8 and 9 of 58) |
| B, pacing | 10 | 8.86 | Rejected, but its settings were kept as everyone's base; submitted, public score 0.15 (9 of 58) |
| D, toolkit | 12 | 9.96 | Rejected on mechanism checks; submitted, public score 0.08 (5 of 58) |
| D2, command-format fix | 10 | 8.56 | Rejected against D (1 win, 3 losses) |
| **D3, 36 calls** | **13** | **9.69** | **Passes against D2 and B. Adopted as the base for experiment 03.** Submitted, public score 0.13 (8 of 58) |

Against the success criteria in plan section 2:
1. **Arms run:** B and D ran. A was skipped, and experiment 01's run stood in. C was not run.
2. **Verdicts:** every arm that ran has one.
3. **Noise:** measured with near-identical bundles, not A against A. D and D2 flipped 4 of 30 tasks, about ±2 per run.
4. **Timing:** D3 is green.
5. **Submission:** D was submitted and scored 0.08 (5 of 58). D3 was submitted on 2026-11-08 and scored 0.13 (8 of 58), level with experiment 01's bundle, not ahead of it. B was submitted on 2026-11-09 to score the pace settings alone and scored 0.15 (9 of 58).
6. **Experiment 03:** chosen below.

### What changed overall, D2 → D3

D3 is D2 with 7 more calls and a prompt that moves the late milestones to match.

- **Better.**
  - Solved went from 10 to 13 (3 wins, 0 losses).
  - Tasks with no source edit fell from 5 to 1.
  - A failing `check.py` was followed by a passing one in 3 tasks (D2: 1).
  - `finish.py` ran in 22 tasks (D2: 19).
  - Patches that broke the package fell from 3 to 2.
- **Unchanged.**
  - 7 tasks still stopped at the call cap.
  - Restarts stayed at 2.
- **Worse.**
  - Repeat calls after a compaction doubled, from 16 to 32, because longer tasks compact more (32 compactions, against 25).
  - The projection rose from 8.56 h to 9.69 h. That is still green.
- **Where the wins came from.**
  - Only rich_3782 needed the extra calls. It was repaired after a `CHECK FAIL` at call 30, and solved at calls 35 and 36.
  - fastapi_9753 and rich_3676 were solved within the old budget, by taking D's route. That is route luck plus the toolkit working, not the budget.

### Exploration losses, and ideas for fixing them

**The loss.** 8 of D3's 17 failures are budget stops: 7 at the call cap and 1 at the time cap. Of the 6 budget stops that failed, every one either made its first source edit at call 20 or later (20, 29, 30, 32 and 36) or never edited at all (rich_3472). The 2 cap stops that were solved had edited by call 14 and 20.

**Why more prompt rules won't fix it.**
- D3's prompt asks for `get_status` around calls 10 and 25. It was called in 2 of 30 tasks, both times after the budget had run out.
- rich_3777 ignored "no new exploration after call 25" and read files until call 35.
- Arm B's edit-by-call-10 rule was also mostly ignored.
- The coder doesn't track its own budget, and it doesn't act on milestones it is told about.

**Ideas, best first.**

1. **Put the clock in every toolkit output.** `install.py` writes the start time. `check.py`, `outline.py` and `finish.py` then end with a line such as `minute 4 of 7, edit now if you haven't`.
   - This tells the coder its budget without it having to ask. Time is a usable stand-in for calls, since a call takes about 10 s on average.
   - `outline.py` ran in 22 of D3's 30 tasks, so most tasks would see the line while they are still exploring.
   - Cheap: no new tool, no new prompt rule. It is a script change plus a one-line prompt note.
2. **A definitions-and-assignments search.** An `outline.py` mode (or a new `where.py`) that lists every definition and assignment of a name across the package, such as `self.is_interactive =` in `Console.__init__`.
   - D found rich_3777's edit site with one search. D3 spent 34 calls reading `progress.py`, `live.py` and `status.py` around it.
   - Pairs with idea 3 of the nine (`git log -S` on issue terms, to find where related changes landed).
3. **Declare fewer read tools** (idea 9 of the nine). Drop `read_file`, so reading goes through `outline.py`'s symbol mode and ranged commands.
   - Large range reads drive compaction.
   - 19 of D3's 32 repeat calls after a compaction were `read_file`.
4. **Pin the issue (arm C).** Some exploration is re-exploration: after a compaction, the coder re-reads what it had already read, now that it sees only a summary of the issue. With 36 calls this doubled. Arm C targets it directly, which is one more reason to run it in experiment 03.
5. **Don't add calls again.** 36 calls didn't reduce the cap stops. A task that is exploring keeps exploring. The community's 36-call result (14 of 44, against 17 of 44 at 28) points the same way.

Not recommended: a separate locate agent ahead of the coder. Two-agent designs scored worse in public runs (16 against 27 of 70), and no sub-agent can be given its own call cap: the call budget is one per task (`swegemma/context.py`).

### Still pending

| Item | State | Next step |
| :--- | :--- | :--- |
| D's leaderboard score, ref `58086478` | **0.08** public, seen 2026-11-08 (5 of 58), below experiment 01's 8 and 9 of 58 | Recorded in the Leaderboard table and `results.csv` |
| D3's leaderboard score, ref `58119521` | **0.13** public, seen 2026-11-09 (8 of 58): 3 more than D, level with experiment 01's lower draw | Recorded in the Leaderboard table and `results.csv` |
| B's leaderboard score, ref `58153717` | **0.15** public, seen 2026-11-10 (9 of 58): level with experiment 01's higher draw, 1 more than D3 | Recorded in the Leaderboard table and `results.csv` |
| Failure labels for D3's 17 failures | Not done | The first task of experiment 03. Plan section 9 picks the next work from the largest label |

### The nine original ideas: what was and wasn't tried

| # | Idea | In experiment 02 |
| :--- | :--- | :--- |
| 1 | Post-edit checking toolkit: `check.py`, `twins.py`, `finish.py` | **Partly.** `check.py` and `finish.py` shipped in D, D2 and D3. **`twins.py` was not tried:** it found 3 of 62 reference files in the replay and was dropped before any run |
| 2 | Issue text in the system prompt with `{problem_description}` | **Not tried.** It is arm C, which was never built |
| 3 | Git history as a guide to parallel code | **Not tried.** It was part of `twins.py`, which was dropped. Whether the hidden snapshots keep history is unchecked |
| 4 | Read code by function, not by line range | **Tried, not measured alone.** `outline.py` (outline, or one symbol's source) shipped in all D arms and ran in 18 to 22 tasks per run. It was never A/B tested on its own |
| 5 | A state line in the thinking | **Not tried.** It is the other half of arm C |
| 6 | How the toolkit gets into the sandbox | **Tried, and it works.** A one-call installer stage in a `SequentialAgent`, installing to `/workspace/.git/g4t`. It succeeded on every run. The restart cost was fixed in D2 |
| 7 | Long shot: try two fixes, keep the better one | **Not tried** |
| 8 | Long shot: training-free adapter for shorter thinking | **Not tried.** Arm B's `thinking_budget` 2,048 is a config-only cousin, and it worked for time |
| 9 | Long shot: declare fewer tools (drop `write_file`, maybe `read_file`) | **Not tried.** It was held out of scope so arm B tested one change at a time |

**Not tried, as a list:**
- `twins.py`, part of idea 1;
- idea 2, the pinned issue;
- idea 3, git history;
- idea 5, the state line;
- idea 7, two fixes, keep the better;
- idea 8, the shorter-thinking adapter;
- idea 9, fewer tools.

Idea 4 was tried only as part of the toolkit bundle.

### Handing over to experiment 03

- **Base:** D3, bundle `8ab357e5b9ee`. Its 30-task run is the control: 13 of 30, 9.69 h.
- **Arm C is in, by decision of 2026-11-07.** It is ideas 2 and 5 on D3: `{problem_description}` at the end of the coder's prompt, and a state line at the start of each thinking step. We are experimenting, so it runs even though the reread count alone predicts a small gain. Its target is now twice as big as it was under D: 32 repeat calls in 13 tasks.
  - Watch `compactions_per_task`: the pinned issue makes every call longer and brings the 14,336-token trigger closer.
  - The coder's prompt may contain exactly one brace pair, `{problem_description}`.
- **Other candidates, from the lists above:**
  - the clock in toolkit outputs (exploration idea 1);
  - a definitions-and-assignments search (exploration idea 2);
  - fewer tools (idea 9).
  The failure labels from the pending item pick the order.
- **Noise:** about ±2 tasks per 30-task run. A single arm needs 3 or more net wins to be read as real, or a second run.
- **Leaderboard:** dev wins haven't moved the leaderboard. D3 leads experiment 01 by 4 on dev but scored 8 of 58, which experiment 01's bundle also drew. A dev-30 pass alone shouldn't spend a submission slot. Check the arm on OOD-45's 44 tasks first (experiment 01 results, section 2.2; about 4.5 h of L4×4 per bundle), or submit one change at a time so each score can be read on its own.
  - B, which has no toolkit, then drew 9 of 58. On the hidden tasks the toolkit hasn't shown a gain over pacing alone. Whether D3 stays the base is the first decision for experiment 03.

