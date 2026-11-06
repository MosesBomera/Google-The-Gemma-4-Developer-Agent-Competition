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
| fastapi_9555 | **yes** | 312 | 24 | 8 | 2 | 14,790 | submitted |
| rich_3782 | no | 420 | 28 | 10 | 2 | 15,591 | time |
| rich_3535 | no | 326 | 22 | 6 | 2 | 14,992 | submitted |
| rich_3472 | no | 196 | 28 | none | 1 | 14,408 | calls |
| rich_3777 | no | 201 | 28 | none | 1 | 16,074 | calls |
| requests_7205 | **yes** | 282 | 25 | 13 | 0 | 10,908 | submitted |
| requests_7427 | **yes** | 252 | 10 | 4 | 0 | 13,730 | submitted |
| httpx_3672 | no | 420 | 14 | 11 | 1 | 17,579 | time |

"First edit (call #)" is the position in the trace, free calls included.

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
| H3 | Pacing | 7 of the 10 tasks that edited did so by call 12 (70%). 2 tasks never edited (17%) |
| H4 | Loops and malformed calls | Longest repeat streak: 2. Malformed calls: 11 of 302 (3.6%): 7 argument names with a stray quote (silently ignored, so the read gets the wrong range), 3 calls rejected for missing parameters (2 of them `bad-string-close`) and 1 unparsed. 0 array arguments |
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

### 2.1 30-task dev set (selected; sandbox check pending)

`select_dev_set_30.py` keeps the 12 tasks of `dev-set-12.txt`, which are all sound in Gluzdov's audit. From the 114 sound tasks it adds 11 FastAPI and 7 Rich tasks, drawn with `random.Random(0)` as the script describes. That gives FastAPI 16, Rich 11, Requests 2 and HTTPX 1. A rerun writes the same file.

Still to do: run `run-local.ipynb` in check mode on `dev-set-30.txt`. It can't be pushed while the GPU shakedown is running on the same notebook. Any task that fails the check goes into `REPLACED` in the script, with its reason.

### 2.6 Heredoc reference editor

`tools/heredoc_reference.py` implements the prompt's editor in 9 lines. `tools/tests/test_heredoc_reference.py` has 7 tests, all passing:

- a unique replace
- an idempotent rerun, which prints `ALREADY APPLIED` and leaves the file unchanged
- an ambiguous match and a missing match, both `NOT FOUND` with nothing changed
- a stray trailing backtick in the old text, which gives `NOT FOUND`
- a stray trailing backtick in the new text, which is written as is with `EDIT APPLIED`, so a later test or syntax check has to catch it
- the command-line entry point
