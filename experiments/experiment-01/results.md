# Experiment 01: Results

Filled in as the milestones in [implementation-plan.md](implementation-plan.md) complete.

---

## Phase 0: Submission

### 0.1 Submission files

`submission/` holds the four files from section 3 of the plan. The changes from experiment 00: agent name `swe_budget_fit_agent`, `max_output_tokens` 8,192, budgets 240 s / 28 calls / 7 min / 80 turns, and the prompt from the report's section 6. The prompt was copied unchanged, with the lines wrapped as in the report.

### 0.2 Prompt checks (2026-11-05)

| Check | Result |
| :--- | :--- |
| No literal shell commands, code fences or JSON-quoted values | Pass: no backticks, no double quotes, and no command names, flags, pipes or heredoc markers |
| No bracketed lists | Pass: no `[`, `]`, `{` or `}` in the prompt |
| No request for visible status text | Pass |
| No "never do X" phrasing | Pass. The only match is the word "Whenever" |
| Call numbers and budget match `eval_config.yaml` | Pass: 28 tool calls and 7 minutes; checkpoints at calls 8, 10, 12 and 20, all within 28. `submit.ipynb` checks again that the stated call and minute budgets match `eval_config.yaml` |
| No longer than Budget-Fit's prompt | Pass: 2,523 characters (about 630 tokens) against 4,677 (about 1,170) |

### 0.3 Harness README diff (2026-11-05)

`HARNESS_README.md` was downloaded through the Kaggle CLI (`kaggle competitions download gemma-4-developer-agent -f HARNESS_README.md`). It is **byte-identical** to our copy in `data/`: both have SHA-256 `445000219b803942…`, 55,940 bytes, and Kaggle still dates the file 2026-10-13. Nothing in this bundle needs changing.

- **Build checksums.** The `metric/gemma-4-developer-agent-wheelhouse` file list still dates the wheels 2026-10-12, with `adk_submission-0.2.13` and `adk_eval_core-0.1.0`. This is the same build the plan assumes.
- **Budget fields.** All four `evaluation:` keys are accepted (README line 98). `timeout_seconds` 240 is under the 300 s command-timeout ceiling. The README says the verification pytest timeout is fixed at 300 s on the scorer (line 560). Task 1.3 still checks this against the source.
- **`max_output_tokens`.** The allowed range is 1 to 32,768. The README's 16,384 advice (line 684) is the advice that experiment 00 followed and that overflowed. This bundle uses 8,192.

### 0.4 Submit notebook

`submit.ipynb` writes the four files, copied byte for byte from `submission/`. It then validates them against the harness rules and builds `/kaggle/working/submission.zip`. The validator is ported from experiment 00's submit notebook and adds three things:

- The prompt must state the `max_tool_calls` and `max_time_minutes` from `eval_config.yaml`. A test confirmed the check fails when `max_tool_calls` is set to 30.
- `thinking_budget` must be below `max_output_tokens`.
- The zip is deterministic: sorted entries, fixed timestamps and modes, and no compression. The same files therefore give the same SHA-256 on any machine.

Run locally on 2026-11-05: every check passes. Two separate builds gave the same hash, and the files the notebook writes match `submission/` exactly.

### 0.5 Bundle hash

| | |
| :--- | :--- |
| `submission.zip` SHA-256 | `1b0385d9c5740e0ccf11ec50c5e514ae0974740dfc8426c1f59bbea5be313ed4` |
| Size | 3,446 bytes, 4 files |
| Kaggle description tag | `exp01 sha256:1b0385d9c574` |

The hash printed by the Kaggle notebook run must match this one. If it doesn't, the notebook and `submission/` no longer agree, so don't submit.

### 0.6 Submission

| Field | Value |
| :--- | :--- |
| Submitted | 2026-11-05 15:05 UTC, submission ref `58027012`, status pending |
| Notebook version | [`bomera/experiment-01-make-the-submission`](https://www.kaggle.com/code/bomera/experiment-01-make-the-submission) version 1, pushed with `kaggle kernels push` using `kaggle/submit/kernel-metadata.json` (now `sh kaggle/push.sh submit`) |
| Hash check | The zip from the Kaggle run has SHA-256 `1b0385d9c574…`, the same as the local build |
| Description | `exp01 sha256:1b0385d9c574 \| Budget-Fit baseline: 8192 out, 240s/28 calls/7 min/80 turns, paced prose prompt` |
| Status | Complete, public score **0.13**, seen 2026-11-06 |
| Queue time | Not measured. The CLI shows only the submission time, 2026-11-05 15:05 UTC |
| Score (solved of 58) | **8 of 58**. 0.13 fits only 8/58 = 0.138 if the leaderboard cuts off at two decimals rather than rounding; 7/58 would show 0.12. Experiment 00's 0.08 is 5/58 = 0.086 under the same rule |

This used the last submission slot for 2026-11-05.

**Draw 2 (task 4.3).** The unchanged zip (same notebook version 1, `1b0385d9c574`) was resubmitted on 2026-11-06 at 10:08 UTC, ref `58054210`. It completed with public score **0.15**, seen 2026-11-07: **9 of 58** (9/58 = 0.155, cut off to 0.15; 8/58 would show 0.13). The same bundle has now scored 8 and 9 of 58, so one draw moves by about 1 task, as the post-mortem expected. The bundle's average so far is 8.5 of 58 (0.147).

**Reading the score.** Up from 5 of 58 to 8 of 58, and the run finished inside the 12 hours. That meets success criterion 1. The score is at the bottom edge of the expected 0.13 to 0.22 and below the expected average of about 10 of 58. It isn't below 0.13, so the plan's "look for an infrastructure failure first" rule doesn't apply. One draw carries about 1 task of noise either way (post-mortem). The local shakedown solved 3 of 12 (25%) against 14% here. That gap is expected: the dev tasks are all sound public tasks, while the hidden tasks come from private repos. Task 4.3's unchanged resubmission will measure our own spread.

---

## Phase 1: Shakedown

### 1.0 Dev set

`dev-set-12.txt` is a byte-for-byte copy of experiment 00's `dev-set.txt`.

### 1.1 Run notebook

`run-local.ipynb` is ported from experiment 00's run notebook (scorer-like sandbox, evaluator, vLLM server). It is generated by a builder script, and every cell parses and passes pyflakes. The mode follows the hardware:

- **No GPU: `check` mode.** Grades each task with a no-op patch and with the reference patch. It uses no GPU quota.
- **4 GPUs: `run` mode.** Starts vLLM and runs the agent.

The notebook refuses to run unless the bundle hashes to `1b0385d9c574`, the zip that was submitted. It is pushed with `sh kaggle/push.sh check|run`. The metadata pins the starter's Python 3.12 image (`docker_image` from `ryanholbrook/getting-started-gemma-4-developer-agent`), so Copy & Edit is no longer needed. Inputs come from the private dataset `bomera/g4dac-experiment-01-inputs`, uploaded from this folder with `sh kaggle/push.sh inputs`.

### 1.6 Dev-set check (check mode, 2026-11-05)

Notebook `bomera/experiment-01-local-run` version 1 ran with no GPU in the pinned image (Python 3.12.13). It took about 6 minutes in total, and grading averaged 5.1 s per task.

- **0 of 12** resolve with a no-op patch.
- **12 of 12** resolve with the reference patch.

Every task is gradable in this sandbox.

| Task | No-op patch | Reference patch | Wheel picks |
| :--- | :--- | :--- | :--- |
| fastapi_14964 | 2 failed, 7 passed | 9 passed | pydantic_core 2.46.4, starlette 0.52.1 |
| fastapi_15030 | 1 error (exit 2) | 33 passed | pydantic_core 2.46.4 |
| fastapi_13713 | 1 failed, 7 passed | 8 passed | pydantic_core 2.46.4, starlette 0.48.0 |
| fastapi_14482 | 1 failed, 2 passed | 3 passed | pydantic_core 2.46.4, starlette 0.50.0 |
| fastapi_9555 | 3 failed, 1 passed | 4 passed | pydantic_core 2.46.4, starlette 0.50.0 |
| rich_3782 | 1 failed, 24 passed | 25 passed | pygments 2.19.2 |
| rich_3535 | 1 failed, 7 passed | 8 passed | |
| rich_3472 | 1 failed, 50 passed | 51 passed | |
| rich_3777 | 1 failed, 98 passed | 99 passed | |
| requests_7205 | 1 failed, 205 passed | 206 passed | charset_normalizer 3.5.2 |
| requests_7427 | 1 failed, 215 passed | 216 passed | charset_normalizer 3.5.2 |
| httpx_3672 | 5 failed, 19 passed | 24 passed | |

Build recorded in `meta.json`: swegemma 0.2.11, adk-submission 0.2.13, adk-eval-core 0.1.0, google-adk 1.36.1 and litellm 1.82.4. The swegemma wheel's SHA-256 starts `9ad876581f3a`.

The agent run (version 2, L4×4) was pushed on 2026-11-05.

### 1.2 Compaction settings

The scorer's `scripts/inference.py` is not in any wheel, so its values come from the two published copies, which agree:

- `HARNESS_README.md` section 7.2 says `compaction_interval` 15, `overlap_size` 2, `token_threshold` 14,336 and `event_retention_size` 5, with context cache `min_tokens` 2,048, `ttl_seconds` 1,800 and `cache_intervals` 10.
- The official starter notebook uses the same values.

`run-local.ipynb` uses these. Our digest's "interval 5" (753225) can't be checked, because the CLI returns only that post's title. The swegemma source defaults both configs to `None` (`swegemma/config.py:117-118`) and passes them to the ADK `App` only when set (`swegemma/harness/agent_runner.py:692-695`).

How ADK 1.36.1 uses the values:

- **Token trigger.** Before every model call, if the last prompt reached 14,336 tokens, all but the last 5 raw events are summarised (`google/adk/flows/llm_flows/compaction.py`, which calls `apps/compaction.py:425`). This is the trigger that fires inside a task.
- **Sliding window.** `compaction_interval` counts user invocations and only runs after an invocation ends (`runners.py:598-609`, `apps/compaction.py:632`). In this harness an invocation ends at each text-only turn. The nudge counter resets after any turn with a tool call (`agent_runner.py:962-973`), so a task can have more than 5 invocations but rarely 15. Interval 5 against 15 therefore matters only on tasks with many nudges.

### 1.3 Grading pytest timeout

In the library, the grading timeout is separate from `timeout_seconds`:

- `verify_task` uses `config.harness.verification_timeout_seconds` (`swegemma/harness/verification.py:634-643`).
- That value defaults to 300 s (`swegemma/budget.py:33`).
- It falls back to the command timeout only when it is `None` (`swegemma/harness/verification.py:637-638`).
- `EvalConfig` sets the two independently (`swegemma/config.py:181-198`).
- Grading also runs pytest with `-o timeout=0`, so `pytest-timeout` is off and only the outer limit applies (`verification.py:631`).

The scorer's `metric.py` is not public. README line 560 and the staff posts (743063, 748428) say it is fixed at 300 s. Budget-Fit's claim that grading reuses `timeout_seconds` is not what the library does. With our 240 s it would make little difference either way.

### 1.4 Compaction summaries

`run-local.ipynb` wraps `LlmEventSummarizer.maybe_summarize_events` (`google/adk/apps/llm_event_summarizer.py`). For every summary it writes the following to `compactions/<id>.jsonl`:

- the prompt sent
- the number of events replaced and their timestamps
- the parts seen, by kind
- the summary text and its token counts

It also wraps `LiteLLMClient.acompletion` (`google/adk/models/lite_llm.py:497`), writing one row per model call to `llm_calls/<id>.jsonl`. Each row has the finish reason, visible content, tool-call argument strings, token counts, and the exception for any failed call. Both wrappers were tested offline against the real google-adk 1.36.1 code: a tool-call response, a `ContextWindowExceededError` (logged, then re-raised unchanged) and a summary.

What the source says about the summariser:

- The summary call is a bare `LlmRequest` with no generation config, so it ignores our sampling settings, as 753225 reports.
- It keeps every part that has text and drops function calls and function responses (`_format_events_for_prompt`). So **summaries never see tool output**: file contents, test results and diffs that the agent read before a compaction are gone afterwards, unless its own text or thoughts restated them.

### 1.5 Trace format and field map

Shakedown run: notebook `bomera/experiment-01-local-run` version 2, on 4 × NVIDIA L4, 2026-11-05. The raw results are in that version's output (`experiment-01-shakedown-12-run-results.zip`).

What each results folder holds:

- `runs.jsonl`: one row per task.
- `traces/trace_<id>.json`: ATIF v1.7 format, with `steps[]`. Each step has:
  - `source` (`system`, `user` or `agent`)
  - `message`: the thinking or text
  - `tool_calls[]`: each with `function_name`, parsed `arguments` and `extra.elapsed_s`
  - `observation.content`: the tool result as a JSON string
  - `metrics`: prompt, completion and cached tokens
  - `extra.event_type`: `thinking`, `final`, `task_prompt`, `system_instruction` or `continuation_nudge`
- `logs/<id>.log`: **empty**. No data.
- `llm_calls/` and `compactions/`: our own logs (task 1.4).

| Metric | Where its data lives |
| :--- | :--- |
| `resolved`, `patch_nonempty` | `runs.jsonl`: `resolved`, `patch` |
| `agent_seconds` | `runs.jsonl`: `agent_seconds` (the harness context's `agent_elapsed_seconds`; setup excluded) |
| `stop_reason` | Time: `runs.jsonl` `agent_error` ("Agent exceeded session timeout"). Calls: a `BudgetExceeded` observation in the trace, or `tool_calls_used` = 28. Nudges: trace steps with `event_type` `continuation_nudge`. Context errors: `llm_calls` rows with `ok` false. Otherwise submitted |
| `tool_calls` | `runs.jsonl`: `tool_calls_used` (counted calls only). Trace `tool_calls[]` also includes the free `get_status` and `submit_patch` |
| `first_edit_call`, `edit_file_failures`, `heredoc_edits`, `repeat_streak`, `test_runs` | Trace `tool_calls[]` arguments plus the next `observation.content` |
| `malformed_calls` | Trace arguments: argument names containing a stray quote or backtick, and observations saying "mandatory input parameters are not present". Unparsed calls: `llm_calls` rows whose `content` holds `<\|tool_call>` and whose `tool_calls` is empty |
| `compactions` | `compactions/*.jsonl` only. **The trace has no compaction steps** |
| `max_prompt_tokens` | `llm_calls`: `prompt_tokens` (rows with `has_tools`). The trace step `metrics` give the same numbers |
| Raw call text before parsing | Only for unparsed calls (`llm_calls` `content`). When vLLM parses a call, the client sees only the parsed arguments. The argument-name artefacts survive parsing and are visible in the trace |

Tasks 2.3 and 2.4 are built against this map.

### 1.6 Shakedown run: results

**3 of 12 resolved** (fastapi_9555, requests_7205, requests_7427). This is in line with check 9's loose reference of about 9 of 30.

| Task | Resolved | Agent s | Counted calls | First edit (call #) | Compactions | Max prompt | Stop |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| fastapi_14964 | no | 116 | 18 | 5 | 0 | 12,857 | submitted |
| fastapi_15030 | no | 421 | 18 | 6 | 2 | 15,156 | time |
| fastapi_13713 | no | 227 | 28 | 14 | 2 | 15,061 | calls |
| fastapi_14482 | no | 346 | 28 | 21 | 2 | 14,728 | calls |
| fastapi_9555 | **yes** | 312 | 24 | 10 | 2 | 14,790 | submitted |
| rich_3782 | no | 420 | 28 | 15 | 2 | 15,591 | time |
| rich_3535 | no | 326 | 22 | 10 | 2 | 14,992 | submitted |
| rich_3472 | no | 196 | 28 | none | 1 | 14,408 | calls |
| rich_3777 | no | 201 | 28 | none | 1 | 16,074 | calls |
| requests_7205 | **yes** | 282 | 25 | 16 | 0 | 10,908 | submitted |
| requests_7427 | **yes** | 252 | 10 | 4 | 0 | 13,730 | submitted |
| httpx_3672 | no | 420 | 14 | 11 | 1 | 17,579 | time |

"First edit (call #)" is the counted-call index of the first change to a source file, from `tools/trace_metrics.py`. Scratch files at the repository root don't count, and neither do the free `get_status` and `submit_patch` calls. Earlier hand counts used the trace position and took scratch-file writes for edits. 4 values changed when the tool replaced them.

**Timing.** These figures are preliminary: the timing gate uses the 30-task run.

- vLLM start-up: 361 s
- Agent seconds: mean 293, median 297, p95 420
- 3 of 12 tasks (25%) hit the 7-minute cap; 10 of 12 (83%) ended with a patch
- Projection for 120 tasks: **10.87 h, green band**

### 1.7 Failure labels

| Task | Label | Why |
| :--- | :--- | :--- |
| fastapi_14964 | `incomplete-fix` | Right file. Submitted after 116 s without running the module's tests, which then failed 4 OpenAPI-schema tests |
| fastapi_15030 | `incomplete-fix` | The reference adds `fastapi/sse.py` and touches 9 files. The agent edited only `responses.py`, so the hidden tests fail at import. Then it hit the time cap |
| fastapi_13713 | `regression` | The first edit (call 14) used an undefined `ExternalDocumentation` in `openapi/models.py`, which breaks `import fastapi`. Before that, 9 consecutive reads of `applications.py` in 100-line pieces, and 2 calls lost to `bad-string-close` |
| fastapi_14482 | `incomplete-fix` | Edited `create_body_model` in `_compat/v1.py` and `v2.py`. The hidden test still errors in route setup. It never ran the module's tests |
| rich_3782 | `regression` | Its `syntax.py` edit turned 1 failing test into 8. A `repro.py` scratch file is also in the patch. It hit the time cap |
| rich_3535 | `incomplete-fix` | Fixed `cells.py` but not the `segment.py` twin. `test_is_single_cell_widths` still fails |
| rich_3472 | `budget-exhausted` | Never edited. It spent 28 calls touring every `@dataclass` in the repo, and read `pretty.py` at call 23 without recognising it |
| rich_3777 | `budget-exhausted` | Never edited. It spent 28 calls on reads and greps across `console.py`, `live.py` and `progress.py` |
| httpx_3672 | `incomplete-fix` | Edited 3 of the 7 reference files and missed the `ahttpx` async twin. Long turns (one 111 s, 3,754 tokens) used up the 7 minutes in 14 calls |

Totals: **`incomplete-fix` 5, `regression` 2, `budget-exhausted` 2**. No `context-overflow`, `compaction-loss`, `empty-patch` from a mechanical fault, `truncated-tool-call` or `patch-apply-failed`.

### 1.8 The post-mortem's causes, checked in experiment 01

| | Cause | Experiment 01 shakedown |
| :--- | :--- | :--- |
| H1 | Context overflow | **Gone.** 0 failed model calls in 312 agent turns. The largest prompt was 17,579 tokens. Compaction ran 15 times in 9 tasks |
| H2 | Budget | 3 tasks hit the time cap, 4 hit the call cap, 5 submitted. Budget is the first cause in only 2 failures |
| H3 | Pacing | **Weaker than intended.** 6 of the 10 tasks that edited did so by counted call 12 (60%, below check 3's two-thirds). The median first edit was call 10.5. 2 tasks never edited (17%) |
| H4 | Loops and malformed calls | Longest repeat streak: 2. Malformed calls (`tools/classify_call_failures.py`): 10, or 3.7% of 271 counted calls. They were 5 `quote-in-key` (a stray quote in an argument name; the tool ignores it, so the read gets the wrong range), 3 `bad-string-close` (each one lost the call), 1 `unknown-arg` and 1 `unparsed`. 0 array arguments |
| H5 | Command timeouts | 0 `TimeoutExceeded` |

### Findings for experiment 02

1. **`write_file` can't write to `/tmp`.** The tool accepts only paths inside `/workspace` (`swegemma/tools/workspace.py:41-49`), and the scorer uses the same code. The prompt's "Keep scratch files in /tmp" caused 7 rejected calls in 7 tasks. Afterwards the model wrote scratch files into the repo, and one (`repro.py`) ended up in a patch. Fix: say scratch files are made through run_command, or give a workspace path that is then deleted.
2. **The model never used the heredoc editor.** All 21 edits went through `edit_file`: 15 applied, 2 failed on `bad-string-close`, and 4 were refused after the call cap. That is a real failure rate of 2 in 17 (12%), against 43% in 747923. The heredoc rule neither helped nor hurt here.
3. **Verification is skipped.** Of the 9 failures, 4 never ran the module's tests, although the prompt asks for this from call 13.
4. **Twins are missed.** 3 `incomplete-fix` tasks left the parallel code untouched: `segment.py`, `ahttpx`, and `sse.py` with its callers. The prompt's "Fix every place with the same logic" isn't enough on its own.
5. **Summaries drop all tool output** but keep the thinking (2.5, now confirmed on real summaries).

Section 9 chooses experiment 02 by the largest label, `incomplete-fix`: contract-copy and twin-fix instructions, and reading neighbouring tests. Findings 1 and 3 are cheap prompt fixes to add. This is provisional until the 30-task run.

---

## Phase 2: early answers

### 2.5 Do thoughts reach the summary?

**Yes, confirmed on the shakedown run.** The 15 summaries were sent 154 thought parts, 15 text parts, and 148 function calls and 148 responses, which were dropped. The summaries restate the agent's reasoning and its plan. The source-level explanation follows.

1. vLLM's `gemma4` reasoning parser returns the thinking as `reasoning_content`.
2. ADK's LiteLLM adapter turns it into `Part(text=..., thought=True)` (`lite_llm.py:412-461`). The offline test showed a response with `reasoning_content` becoming a thought part plus a function-call part.
3. The summariser keeps every part with text and doesn't filter on `thought`. The offline test's summary prompt contained the thought text (`STATE: files a.py`) and not the tool call or its output.

The `parts.thought` count in `compactions/*.jsonl` will confirm this on the shakedown run. If it holds, the state-line idea is worth testing in experiment 02. The thinking is the only route by which the agent can carry facts through a compaction.

### 2.7 Heredocs in the local sandbox

Tested on 2026-11-05 with the real `swegemma.sandbox.subprocess.SubprocessManager` from 0.2.11, using a python3 heredoc editor as the prompt describes:

| Case | Printed |
| :--- | :--- |
| Edit with a docstring, quotes and an apostrophe | `EDIT APPLIED` |
| The same edit again | `ALREADY APPLIED` |
| Old text contains a `/tmp` literal | `EDIT APPLIED` |
| New text contains a `/workspace` literal | `EDIT APPLIED` |

Heredoc edits work. The sandbox rewrites `/tmp` and `/workspace` anywhere in the command text, heredoc bodies included (`sandbox/subprocess.py:441-448`). It rewrites the old text and the file content the same way, so matching still works. The side effect is that a literal `/tmp/...` in new text is written to the file as the host path. That can change a local patch's content in that rare case, but not on the scorer, which uses Docker. No fix is needed. Note also that `/workspace.` is not rewritten, because the pattern stops at a following `.`.

### 2.1 30-task dev set (done)

`select_dev_set_30.py` keeps the 12 tasks of `dev-set-12.txt`, which are all sound in Gluzdov's audit. From the 114 sound tasks it adds 11 FastAPI and 7 Rich tasks, drawn with `random.Random(0)` as the script describes. That gives FastAPI 16, Rich 11, Requests 2 and HTTPX 1. A rerun writes the same file.

**Sandbox check, first pass (2026-11-06, notebook version 3, CPU).** With no-op patches 0 of 30 resolve. With reference patches 28 of 30 do. The two failures were rich_3064 and rich_3296. Both fail even with the reference patch, because the tests compare exact ANSI colours and our sandbox has a newer Pygments than those tests were written for. rich_3782 has the same issue, which our calibration fixes. Gluzdov's audit marks both `dependency_repaired=1`. Following the plan, they were added to `REPLACED` in the script rather than calibrated by guesswork. The next draws, rich_4079 and rich_3052, took their place. **Second pass (version 4).** With no-op patches 0 of 30 resolve, and with reference patches 29 of 30 do. rich_3052 passes. rich_4079 fails for the same reason, Pygments colouring `print` differently, so it was replaced by the next draw, rich_3882. All three failures carry `dependency_repaired=1` in Gluzdov's audit. The flag alone doesn't predict failure, though: flagged fastapi_14964 and fastapi_14962 pass, and so does rich_3782 with its calibration. **Third pass (version 5): 0 of 30 resolve unfixed, 30 of 30 resolve with the reference patch.** rich_3882 passes. Grading averages 5.0 s per task. `dev-set-30.txt` is now final: the 12 shakedown tasks, plus fastapi_14297, 14962, 14479, 14609, 15800, 15661, 9425, 13786, 14099, 14448 and 9753, plus rich_3676, 3067, 3180, 2725, 2943, 3052 and 3882. Replaced: rich_3064, rich_3296 and rich_4079, all for Pygments colour differences.

### 2.6 Heredoc reference editor

`tools/heredoc_reference.py` implements the prompt's editor in 9 lines. `tools/tests/test_heredoc_reference.py` has 7 tests, all passing:

- a unique replace
- an idempotent rerun, which prints `ALREADY APPLIED` and leaves the file unchanged
- an ambiguous match and a missing match, both `NOT FOUND` with nothing changed
- a stray trailing backtick in the old text, which gives `NOT FOUND`
- a stray trailing backtick in the new text, which is written as is with `EDIT APPLIED`, so a later test or syntax check has to catch it
- the command-line entry point

### 2.3 and 2.4 Trace tools

- **`tools/classify_call_failures.py RESULTS_DIR`** sorts every failed, malformed or unparsed call into the plan's classes. It adds two classes this run showed, `quote-in-key` and `outside-workspace`, plus `unknown-arg`.
- **`tools/trace_metrics.py RESULTS_DIR [--csv OUT]`** writes the section 5 metrics per task and prints the headline numbers.
- **`tools/tests/`** has 24 offline tests, all passing. They cover each call class on hand-written examples, including the 756051 value-turned-key signature and the three signatures seen in the shakedown, and a hand-built results folder for the metrics.

**Checked on the shakedown.**

- The classifier's 3 `bad-string-close`, 5 `quote-in-key`, 1 `unknown-arg`, 7 `outside-workspace` and 1 `unparsed` match a reading of the traces. My first rough count of 7 `quote-in-key` had counted the two `bad-string-close` calls twice.
- The metrics match a hand count on fastapi_13713, fastapi_9555 and requests_7205. Two of my hand counts were wrong and the tool was right:
  - fastapi_9555's first edit was a `python3 -c` rewrite of `models.py` at call 10, not the `repro.py` write.
  - requests_7205's call 13 wrote a scratch test file. Its first source edit is call 16.

**Shakedown headline from the tools.** Resolved 3 of 12. Patch rate 0.83. No source edit in 0.17 of tasks. Median first edit at call 10.5, and 0.60 of tasks that edited did so by call 12. Malformed calls 0.037 per call. `edit_file` failure rate 0.12. No heredoc edits. 1.25 compactions per task. 0 context errors. 0.25 of tasks hit the time cap. Stops: 5 submitted, 3 time, 4 calls.


### 2.2 OOD-45 survey, for experiment 02

`rodrigospalma/ood45-bugfix-split` (CC BY 4.0, frozen 2026-10-18) was surveyed on 2026-11-06 from its README and `tasks.jsonl`, without a GPU.

**What it is.** 45 bug fixes from 17 Python repositories that are not among the four public repos, merged upstream between 2026-09-18 and 2026-10-03, after the Gemma 4 release.

- **Per repo:** great-tables 12, filesystem_spec 7, kedro 4, feast 3, tox 3, then 2 each for iceberg-python, pint, py-shiny and pyjanitor, and 1 each for apprise, plotnine, kedro-viz, pdm, polars, cachetools, urllib3 and nox.
- **Size:** small fixes, with a median of 6 changed source lines. Only 3 touch more than one source file.
- **Authorship:** one contributor wrote all 45. The README says to report a per-repo macro average because great-tables dominates.

**Format.** It uses the `swegemma` task format: `tasks.jsonl` (`instance_id`, `repo`, `base_commit`, `problem_statement`, `patch`, `test_patch`, `FAIL_TO_PASS`, `PASS_TO_PASS`), plus `snapshots/<id>.tgz`. So the harness `Evaluator` can read it as it is. Extra fields:

- `problem_statement_rewritten` (`g1`) and `problem_statement_original` (`g2`). The rewrite removes fix material such as the file to edit and the buggy line. 43 of the 45 originals leak some of it.
- `env_overlay` (14 tasks), `interface_hint` (5), `spec_added` (7), `private_api_f2p` (7) and `test_coupled` (1).

**Wheels.** `wheels/house/` stores each wheel once. `wheels/<set>/manifest.json` maps each repo to its wheels, and the `x86_64-cp312` set matches our notebook's Python. `urllib3_5279` can't run on 3.12 (it needs Python 3.13's `asyncio.QueueShutDown`), which leaves **44 usable tasks**.

**What our sandbox would need.** Our `setup_env` is built for the four public repos: `OWN_PACKAGE`, `ONLY_FOR`, `CALIBRATION` and a pyproject-only resolver. It can't grade OOD-45 as it is. Two options:

1. **Recommended: use the dataset's own `tools/ood45_harness.py`.** Its `setup()` accepts swegemma 0.2.11 and handles the per-repo wheel sets. It installs each task's dependencies in the subprocess sandbox and adds what the Docker image has preinstalled (pytest-timeout 2.1.0, hatchling, editables, pdm-backend). It applies the `env_overlay` items: extra `.pth` paths for feast and polars, `pytest-asyncio` for 11 tasks, pyarrow for pyjanitor, and drops `lz4` and `pytest-lazy-fixture`. It also hides tox's plugin. A copy of `run-local.ipynb` would switch to it with a task-set flag. This is third-party code that runs in our notebook, so read it in full before using it.
2. Generalise our `setup_env` to read `manifest.json` and apply `env_overlay` ourselves. That is more work, and we would have to recheck each repo.

Either way, the first step is a CPU check-mode run: gold resolves and the empty patch fails on all 44.

**Cautions for experiment 02.**

- **The sandbox doesn't confine shell commands.** The agent could read `/kaggle/input/.../tasks.jsonl`, gold patch included. Audit the tool calls for paths under `/kaggle/input` before trusting a score; the dataset's `tools/analyze_g1g2.py` does this.
- **Pick one statement set and report it.** Use `g1` (rewritten) as the main measure. Use `g2` (original) as the closer match to how the public tasks are written, since those are mined from pull requests and leak in the same way.
- **Report with and without** the 14 `env_overlay` tasks and the 9 `interface_hint` or `spec_added` tasks, as the README asks.
- **Cost.** At about 6 minutes per task including setup, one bundle on 44 tasks takes about 4.5 h of L4×4 time, plus vLLM start-up. A paired A/B takes about 9 to 10 h, a large share of a weekly GPU quota. Consider running OOD-45 only for the final comparison, and doing paired screening on the 30-task dev set.

---

## Phase 3: Local run on 30 tasks

### In plain terms

The agent solved **9 of the 30 tasks**, about what we expected. It is fast enough: a full 120-task run is projected at about 10 hours, inside the 12-hour limit.

The 21 failures come down to four problems:

1. **It starts editing too late.** In 8 tasks it never changed any code. It kept reading files and searching until it ran out of tool calls or time. This is the biggest problem.
2. **It thinks too long on a few turns.** Now and then it writes a very long chain of reasoning before acting, about 1.5 minutes for one step. Those few turns are 2% of steps but use 28% of the model's time, and they are why tasks hit the 7-minute limit.
3. **It doesn't check its own work.** Most failed tasks that changed code never ran the project's tests. In 3 tasks the change broke the code so badly that nothing could even load, and one test run would have shown it.
4. **It wastes calls on our own prompt mistakes:**
   - The prompt tells it to put scratch files in `/tmp`, which isn't allowed. That cost a call in 16 of 30 tasks.
   - After submitting, it sometimes calls "submit" dozens of times instead of just finishing.

There was a smaller issue too. When the conversation gets long, the system summarises it, and the summary drops the file contents. Sometimes the agent then re-reads the same files.

**Results are noisy.** The same agent on the same 12 tasks got 3 of 12 both times, but 2 tasks flipped. Any future comparison has to run old and new versions on the same tasks, side by side.

**What to do next** (details in 4.4):

1. **Build experiment 02 around editing sooner.** Cap the thinking at 2,048 tokens instead of 4,096 to cut the long turns. Push for the first edit by call 10, and have it list likely files in one go instead of reading them one by one.
2. **Make three cheap fixes to the prompt:**
   - Make scratch files with a shell command inside the workspace, not in `/tmp`.
   - Run the module's tests once after the first edit.
   - Reply with plain text after submitting.
3. **Test it fairly.** Run experiment 01 and experiment 02 on the same 30 tasks and compare them. Only keep a change if it wins there, then submit it to the leaderboard.
4. **Later (experiment 03):** improve fix quality, for example by reading nearby tests and fixing every copy of the same code. That targets the "partial fix" failures.

The sections below hold the evidence for each point.

### 3.1 The run

Run on 2026-11-06 with notebook version 6 of [`bomera/experiment-01-local-run`](https://www.kaggle.com/code/bomera/experiment-01-local-run), on 4 L4 GPUs, using `dev-set-30.txt` and bundle `1b0385d9c574` (the hash is checked in the notebook). The notebook ran for 2.45 h. The raw traces are in that version's output, `experiment-01-dev-30-run-results.zip`. The summaries committed here are in [`runs/dev-30/`](runs/dev-30/): `metrics.csv` from `trace_metrics.py`, `call-failures.jsonl` from `classify_call_failures.py`, and `meta.json`.

### 3.2 Metrics and call failures

**9 of 30 resolved:** fastapi_9555, fastapi_14297, fastapi_9753, requests_7205, httpx_3672, rich_3067, rich_2725, rich_2943 and rich_3882.

| Task | Resolved | Agent s | Calls | Stop | First edit | Test runs | Compactions | Max prompt |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| fastapi_14964 | no | 163 | 24 | submitted | 9 | 0 | 0 | 13,890 |
| fastapi_15030 | no | 226 | 21 | submitted | 6 | 1 | 1 | 14,549 |
| fastapi_13713 | no | 197 | 28 | calls | 16 | 0 | 1 | 14,469 |
| fastapi_14482 | no | 412 | 28 | calls | none | 1 | 2 | 16,046 |
| fastapi_9555 | **yes** | 150 | 14 | submitted | 9 | 0 | 1 | 14,428 |
| rich_3782 | no | 301 | 28 | calls | none | 0 | 2 | 15,186 |
| rich_3535 | no | 392 | 27 | submitted | 17 | 2 | 2 | 15,863 |
| rich_3472 | no | 207 | 28 | calls | none | 0 | 1 | 15,598 |
| rich_3777 | no | 136 | 28 | calls | none | 0 | 1 | 14,605 |
| requests_7205 | **yes** | 112 | 13 | submitted | 6 | 1 | 0 | 8,934 |
| requests_7427 | no | 202 | 13 | submitted | 6 | 1 | 0 | 13,457 |
| httpx_3672 | **yes** | 370 | 28 | submitted | 13 | 1 | 2 | 15,475 |
| fastapi_14297 | **yes** | 229 | 28 | calls | 11 | 1 | 2 | 14,983 |
| fastapi_14962 | no | 324 | 26 | submitted | 13 | 3 | 1 | 16,526 |
| fastapi_14479 | no | 76 | 13 | submitted | 7 | 0 | 0 | 12,053 |
| fastapi_14609 | no | 395 | 28 | calls | 12 | 0 | 2 | 15,815 |
| fastapi_15800 | no | 176 | 28 | calls | none | 0 | 1 | 14,439 |
| fastapi_15661 | no | 420 | 14 | time | none | 0 | 1 | 17,211 |
| fastapi_9425 | no | 420 | 28 | calls | none | 0 | 1 | 14,766 |
| fastapi_13786 | no | 420 | 16 | time | 16 | 0 | 1 | 15,397 |
| fastapi_14099 | no | 420 | 24 | time | 18 | 0 | 1 | 14,342 |
| fastapi_14448 | no | 389 | 27 | submitted | 12 | 0 | 1 | 14,928 |
| fastapi_9753 | **yes** | 318 | 24 | submitted | 8 | 0 | 1 | 14,461 |
| rich_3676 | no | 214 | 28 | submitted | 13 | 2 | 1 | 14,914 |
| rich_3067 | **yes** | 185 | 25 | submitted | 20 | 1 | 1 | 14,515 |
| rich_3180 | no | 420 | 24 | time | none | 0 | 1 | 14,364 |
| rich_2725 | **yes** | 114 | 19 | submitted | 11 | 2 | 0 | 11,282 |
| rich_2943 | **yes** | 103 | 23 | submitted | 20 | 1 | 0 | 10,199 |
| rich_3052 | no | 420 | 10 | time | 3 | 0 | 0 | 12,516 |
| rich_3882 | **yes** | 103 | 21 | submitted | 21 | 1 | 0 | 8,645 |

"Stop" is the first budget that ran out. Two fixes to `trace_metrics.py` came out of reading this run, each with a test (26 tests now pass):

- **Stop reason.** A refused call now wins over a later time or turn stop. fastapi_9425 hit the call cap and then looped on `submit_patch` until the 7 minutes ran out, so its stop is `calls`, not `time`.
- **Heredocs.** Only a heredoc fed to python counts as a heredoc edit. The two "heredocs with no result" in the first pass were `cat <<EOF > scratch.py` writes.

**Headline.**

| Measure | 30-task run | Shakedown (12) |
| :--- | ---: | ---: |
| Resolved | 9 of 30 (30%) | 3 of 12 |
| Patch rate (a source file changed) | 0.73 | 0.83 |
| No source edit | 0.27 (8 tasks) | 0.17 |
| Median first edit (call #) | 12 | 10.5 |
| First edit by call 12, among tasks that edited | 0.55 (12 of 22) | 0.60 |
| Malformed calls per counted call | 0.026 (18 of 686) | 0.037 |
| `edit_file` failure rate | 0.19 (11 of 59) | 0.12 |
| Heredoc edits / with no printed result | 4 / 0 | 0 / 0 |
| Compactions per task | 0.93 | 1.25 |
| Context errors | 0 | 0 |
| Hit the 7-minute cap | 0.20 (6 tasks) | 0.25 |
| Stops | 16 submitted, 9 calls, 5 time | 5, 4, 3 |

**Call failures** (`classify_call_failures.py`):

| Class | Calls | Where |
| :--- | ---: | :--- |
| `outside-workspace` | 16 | `write_file` to `/tmp`, in 16 of 30 tasks. Each one is a lost call |
| `bad-string-close` | 8 | 7 are one streak of identical `edit_file` calls in rich_3882 (calls 14 to 20), which still resolved with a later edit; 1 in fastapi_9555 |
| `other` | 6 | 5 `edit_file` calls whose old text didn't match, 1 `read_file` error |
| `quote-in-key` | 4 | `start_line"` and `end_line"` in fastapi_13713 and httpx_3672 (3 in a row) |
| `array-for-string`, `plain-quoted`, `unknown-arg`, `applied-then-bash-error`, `unparsed` | 0 | |

**Other things the traces show.**

- **Edits mostly go through `edit_file` and `python3 -c` scripts.** There were 59 `edit_file` calls and 12 `python3 -c` scripts that printed `EDIT APPLIED`, against 4 heredoc edits, all applied. The model borrowed the heredoc's `EDIT APPLIED` convention but used `python3 -c '...'` instead.
- **`submit_patch` loops.** After the call cap, 3 tasks called `submit_patch` again and again instead of replying with text: rich_3782 49 times and fastapi_14609 51 times, until the 80-turn limit, and fastapi_9425 32 times, until the time cap. These calls are free, so they don't change the result, but they use agent time.
- **One command timeout (H5).** rich_3052's call 5 was a `python3 -c` edit script whose `while` loop never advanced, and it ran for the full 240 s.
- **Long thinking turns.** 20 of the 899 model calls (2%) produced more than 2,048 tokens. They took 1,886 s, which is 28% of all model time, at about 94 s each (34 tokens/s). The median call produces 80 tokens. These turns are what cost the time-capped tasks: fastapi_15661 used 14 calls in 420 s, fastapi_13786 16 and rich_3180 24.
- **Re-reading after compaction.** In 8 tasks, 21 calls after a compaction exactly repeated a call made before it: fastapi_14482 4, rich_3472 4, httpx_3672 4, rich_3777 3, fastapi_15030 2, rich_3782 2, fastapi_14297 1 and rich_3180 1. That is 3% of all calls. The summaries keep the thinking but drop tool output (2.5), so file contents read before a compaction are gone.
- **Run-to-run noise.** The 12 shakedown tasks resolved 3 of 12 again, but not the same 3: requests_7427 flipped to a fail and httpx_3672 flipped to a pass. That is 2 of 12 tasks changing outcome between two runs of the same bundle, at temperature 0.2.

### 3.3 Failure labels

Labels are experiment 00's eight plus `context-overflow` and `compaction-loss`. The task records carry no FAIL_TO_PASS or PASS_TO_PASS lists, so I used `test_patch` as the guide:

- A failing test in a file that `test_patch` touches is a FAIL_TO_PASS failure, labelled `incomplete-fix`.
- An import or syntax error that breaks every test is a `regression`.

Where two labels apply, the earlier cause in the trace wins. A cause that also played a part is listed after it.

| Task | Label | Also |
| :--- | :--- | :--- |
| fastapi_14964 | `incomplete-fix` | Never ran the tests |
| fastapi_15030 | `incomplete-fix` | Compaction re-reads (2) |
| fastapi_13713 | `regression` | `quote-in-key`, never ran the module's tests |
| fastapi_14482 | `compaction-loss` | Call cap |
| rich_3782 | `budget-exhausted` | Compaction re-reads (2), `submit_patch` loop |
| rich_3535 | `incomplete-fix` | |
| rich_3472 | `budget-exhausted` | Compaction re-reads (4) |
| rich_3777 | `budget-exhausted` | Compaction re-reads (3) |
| requests_7427 | `incomplete-fix` | |
| fastapi_14962 | `incomplete-fix` | |
| fastapi_14479 | `incomplete-fix` | Submitted at 76 s with 15 calls unused |
| fastapi_14609 | `regression` | `submit_patch` loop |
| fastapi_15800 | `budget-exhausted` | |
| fastapi_15661 | `budget-exhausted` | Long thinking turns |
| fastapi_9425 | `budget-exhausted` | `submit_patch` loop |
| fastapi_13786 | `regression` | Long thinking turns |
| fastapi_14099 | `budget-exhausted` | Long thinking turns |
| fastapi_14448 | `incomplete-fix` | Never ran the tests |
| rich_3676 | `incomplete-fix` | Missed the `default_styles.py` twin |
| rich_3180 | `budget-exhausted` | Long thinking turns |
| rich_3052 | `incomplete-fix` | 240 s command timeout |

Totals: **`incomplete-fix` 9, `budget-exhausted` 8, `regression` 3, `compaction-loss` 1.** No `context-overflow`, `empty-patch` from a mechanical fault, `truncated-tool-call`, `patch-apply-failed`, `wrong-location` or `junk-in-patch`. Scratch files did end up in 3 patches (rich_3782, fastapi_9425 and rich_3180), but each of those tasks had no source change anyway.

Of the 8 `budget-exhausted` tasks, 4 ran out of calls while still reading (rich_3472, rich_3777, fastapi_15800 and fastapi_9425). 4 ran out of time with between 14 and 24 calls used, because of long thinking turns (fastapi_15661, fastapi_14099 and rich_3180) or the command timeout. rich_3782 is in the first group: it had the right one-line fix ready when its edit was refused after the cap.

### 3.4 Expectation checks (section 7)

| # | Check | Expected | Measured | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `context-overflow` failures | 0 | 0. Largest prompt 17,211 tokens | **Pass** |
| 2 | Tasks with no source edit | 15% or fewer | 27% (8 of 30) | **Falls short** |
| 3 | First edit by call 12, among tasks with an edit | Two thirds or more | 55% (12 of 22) | **Falls short** |
| 4 | Patch rate | 75% or more | 73% (22 of 30) | **Falls short**, by 1 task |
| 5 | Hit the 7-minute cap | 30% or fewer | 20% (6 of 30) | **Pass** |
| 6 | `edit_file` failure rate | Well under 43% | 19% (11 of 59), 7 of them one streak | **Pass** |
| 7 | Heredoc edits with no printed result | Under a quarter | 0 of 4 | **Pass**, but heredocs were hardly used |
| 8 | `array-for-string` calls | 0 | 0 | **Pass** |
| 9 | Resolved | About 9 of 30 | 9 of 30 | **Met** |

Checks 2, 3 and 4 fall short, and all three measure the same thing: **pacing**. The prompt's edit deadline isn't holding. 8 tasks never edited a source file, and 10 of the 22 that did edited after call 12.

### 3.5 What went wrong, one line per failed task

- **fastapi_14964.** It added `__init__(*args, **kwargs)` overrides to deprecate `ORJSONResponse` and `UJSONResponse`. That hides the `status_code` parameter that FastAPI reads from the signature, so 2 OpenAPI tests fail with `UnboundLocalError`. It submitted after checking only its own scratch script, without running the repository's tests.
- **fastapi_15030.** It added `EventSourceResponse` to `responses.py`. The tests import a new `fastapi.sse` module (the reference changes 9 files), so they fail at import. Same failure as in the shakedown.
- **fastapi_13713.** Its `python3 -c` edit inserted an `Annotated[` parameter without the closing `] = None,`. The resulting `SyntaxError` breaks `import fastapi`. It saw the error at call 25 but spent its last 3 calls reading, then hit the cap.
- **fastapi_14482.** By call 11 it had found `create_model_field` in `fastapi/utils.py` and its callers. A compaction after call 14 dropped what it had read, and calls 16 to 22 repeat calls 5 to 11. Its edit attempt came after the cap.
- **rich_3782.** It reasoned out the right fix, `Measurement(self._numbers_column_width + padding, width)`, but the edit was refused because the call cap had already been reached. Calls 13 and 14 repeat calls 4 and 5 after a compaction. Then 49 `submit_patch` calls ran into the turn limit. Only `repro.py` and `repro_ln.py` are in the patch.
- **rich_3535.** It widened the regex range ` -o` to `~`. It didn't see the missing `-` in ` ˿` or the box-drawing range, so `_is_single_cell_widths('┌')` still fails. It ran `tests/test_cells.py`, which passed, because the new test comes from the hidden `test_patch`.
- **rich_3472.** It toured every `@dataclass` in the repo: `table.py`, `console.py`, `traceback.py`, `_ratio.py` and `pretty.py`. It read `pretty.py` at call 10 without recognising it as the place to fix, then settled on `table.py`, and that edit was refused after the cap. Same failure as in the shakedown.
- **rich_3777.** 28 calls of reads and greps across `console.py`, `progress.py`, `live.py` and `status.py`, and never edited. In the end it named `Console.is_interactive` as the fix. Same failure as in the shakedown.
- **requests_7427.** Its domain-boundary rewrite matches a `host:port` entry only exactly, so `www.newdomain.com:1234` no longer matches `newdomain.com:1234`. Existing tests passed. This task passed in the shakedown.
- **fastapi_14962.** It added a `dump_json` fast path keyed on `actual_response_class is JSONResponse`. That also catches routes that set `response_class=JSONResponse` explicitly, which the new test says must keep using `json.dumps`. The reference keys on the default placeholder instead. The tutorial010 test also needs a `docs_src` change.
- **fastapi_14479.** It added the message "Query param 'q' must be of one of the supported types". The tests expect "Query parameter 'q' must be one of the supported types". The issue doesn't give the wording. It submitted at 76 s, with 15 calls unused and no test run.
- **fastapi_14609.** Its first edit removed `from fastapi._compat import may_v1` and its next 15 edits removed v1 branches one at a time. It ran out of calls before removing them all, so `may_v1` is undefined and every test errors at import. Then 51 `submit_patch` calls ran into the turn limit.
- **fastapi_15800.** 28 calls reading a 5,000-line `routing.py` in pieces, looking for where to add `frontend()`. It never edited.
- **fastapi_15661.** The fix is a new `scripts/prepare_release.py`. It searched for "release" for 14 calls, each turn taking up to 127 s of thinking, and hit the time cap without editing.
- **fastapi_9425.** It found `get_typed_return_annotation` and `serialize_response` but never edited. It lost a call on the `/tmp` write, wrote `repro.py`, and after the call cap looped on `submit_patch` until the time cap.
- **fastapi_13786.** It rewrote `APIKeyBase` to raise 401 using `HTTP_401_UNAUTHORIZED` but never imported it, so the security test modules fail at import. It made only 16 calls in 7 minutes, with turns of up to 110 s of thinking. Its heredoc was unquoted (`<<EOF`), so bash ran the backticks in the docstring, which shows as `/docs: No such file`.
- **fastapi_14099.** It read `routing.py` and the dependency code for 21 calls. It then added one import, and its two attempts at the real edit failed: a `python3 -c` error and a `/tmp` write. Then it hit the time cap.
- **fastapi_14448.** It replaced the callable checks with new helpers in `utils.py`. Its repro passed, but 4 class-instance and wrapped-generator cases in the new test still fail. It never ran the test suite.
- **rich_3676.** It stored the notes as `str(list)` instead of a list and missed the `traceback.notes` style in `default_styles.py`. Its last call tried that edit, but the old text didn't match.
- **rich_3180.** It wrote 4 versions of `/workspace/repro.py` and read `_wrap.py`, `cells.py` and `text.py`, but never edited a source file. It used 24 calls in 7 minutes, with turns of up to 123 s.
- **rich_3052.** Its `case_sensitive` option compares in lower case but returns what the user typed, `'FoO'`, where the test wants the matching choice, `'foo'`. Its call 5 edit script looped for the full 240 s, and the time cap came before any test run.

**Patterns.**

1. **Pacing is the biggest gap.** 8 failures never got an edit in. In 4 of them the calls ran out during reading and in 4 the time ran out, mostly in long thinking turns. Check 3's 55% shows the edit deadline isn't holding even in tasks that do edit.
2. **Unverified edits.** 8 of the 13 failures that changed a source file never ran pytest, and rich_3676 ran it only on its own scratch test. 3 of those broke the import (`regression`), which a single test run would have shown.
3. **`/tmp` is still in the prompt.** 16 of 30 tasks lost a call to it (finding 1 of the shakedown).
4. **Twin misses are rarer than in the shakedown.** 1 of 9 `incomplete-fix` (rich_3676) is a clear twin miss. Most of the rest are partial fixes that a closer reading of the issue or the neighbouring tests might have caught (requests_7427, rich_3535, rich_3052, fastapi_14448). 2 depend on details outside the issue (fastapi_14479's exact wording, fastapi_14962's `docs_src`).

---

## Phase 4: Timing and leaderboard

### 4.1 Timing band (30-task run, L4×4)

| Measure | Value |
| :--- | ---: |
| vLLM start-up | 363 s |
| Agent seconds: mean, median, p95 | 267, 228, 420 |
| Hit the 7-minute cap | 20% (6 of 30) |
| Ended with a source patch | 73% |
| **Projection for 120 tasks** | **10.01 h, green band** (±0.5 h: 9.5 to 10.5 h) |

Projection: (363 + 8,013 × 120 / 30 + 30 × 120) / 3,600 = 10.01 h.

The leaderboard run of the same bundle finished inside the 12 hours (0.6), which agrees with this. The `submit_patch` loops (3.2) waste agent time. Ending them would make the projection a little shorter.

### 4.4 Experiment 02: recommendation

Section 9 picks by the largest label, `incomplete-fix` (9). `budget-exhausted` is a close second (8), and the three checks that fell short (2, 3 and 4) all point to pacing.

**Recommended:** experiment 02 tests the **pacing** row of section 9 as its main change:

- thinking budget 2,048 instead of 4,096, aimed at the long thinking turns
- batched candidate listing
- an edit deadline at call 10

Three cheap prompt fixes come with it, each from a pattern above:

1. Make scratch files through `run_command`, never `/tmp`.
2. Run the module's tests once after the first edit.
3. After `submit_patch`, reply with text only.

The `incomplete-fix` changes (contract-copy, twin fixes, reading neighbouring tests) become experiment 03. They could also join experiment 02 if the paired screen can afford two arms. Either way, the runs should be paired against this bundle on the same 30 tasks: 2 of the 12 repeated tasks changed outcome between two runs of the same bundle.
