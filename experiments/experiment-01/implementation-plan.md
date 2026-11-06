# Experiment 01: Budget-Fit Baseline, Implementation Plan

**Written:** 2026-11-05
**Status:** Phases 0 to 3 done. 30-task local run: 9 of 30 resolved, 10.01 h projected (green). Draw 1 (ref 58027012) scored 0.13 = 8 of 58; draw 2 (ref 58054210) pending. Experiment 02 recommended in results.md 4.4. See [results.md](results.md)
**Design:** [way-forward-report.md, section 6](../experiment-00/way-forward-report.md#6-experiment-01-budget-fit-baseline). This plan turns that design into tasks, files and checks. It follows the report except in one place: the report runs experiment 00 locally (its milestone 2) and compares the two bundles in pairs. This plan runs only experiment 01 locally, and checks its mechanisms against measured expectations instead (section 7). Experiment 00's only result stays its leaderboard score, 5 of 58.
**Background:** [post-mortem.md](../experiment-00/post-mortem.md), [ideas-to-0.40.md](../experiment-00/ideas-to-0.40.md) (lever A), [promising-ideas-and-things-not-to-try.md](../../docs/promising-ideas-and-things-not-to-try.md).

---

## 1. Goal and success criteria

**Goal.** Stop losing tasks to mechanics, and build the measurement tools every later experiment will use.

**Hypothesis.** With the Budget-Fit budgets, a paced prompt, heredoc edits and prose instructions, the average rises from about 5 to about 10 of 58 (0.17). Any single draw lands between about 0.13 and 0.22. The run projects to at most 11.0 hours.

Experiment 01 is done when all of these hold:

| # | Criterion | Measured by |
| :--- | :--- | :--- |
| 1 | The package is submitted and scores without running out of time | Leaderboard |
| 2 | Experiment 01 has run on the 30 local tasks, and every failure is labelled | `runs.jsonl`, failure labels |
| 3 | The local run meets the expectation checks in section 7, or we know which mechanism fell short | `results.md` |
| 4 | Projected 120-task runtime is in the green or amber band | Timing gate (section 6) |
| 5 | The trace tools (metrics extractor, call-failure classifier) run on any results folder | Scripts in `tools/` |
| 6 | Experiment 02 is chosen from the failure labels | Section 9 |

Leaderboard expectation: 0.13 to 0.22 on one draw. A draw below 0.13 is a reason to look for an infrastructure failure first, then a bug, before blaming the design.

---

## 2. Scope

**In scope**

- The four submission files, changed as in section 3.
- A submit notebook and a local-run notebook.
- Trace tools: a metrics extractor and a call-failure classifier.
- A 30-task dev set.
- A survey of OOD-45, so experiment 02 can use it as a check set (task 2.2).
- Timing on Kaggle L4×4 and the runtime projection.
- One leaderboard draw, and one resubmission later.

**Out of scope** (each has its own place in the calendar)

- Local runs of the experiment 00 bundle.
- The E4B port and the rank-128 adapter. These are a separate experiment that starts on 7 Nov from this bundle.
- LoRA. Go/no-go on 15 Nov.
- Graph tools, sub-agents, skills and array-argument tools. All have been measured as worse, or carry the parser-hang risk.
- The one-line state in the thinking. That is an experiment 02 candidate, and needs the check in task 2.5 first.
- Sampling changes (temperature 1.0, `top_k` 64, thinking 2,048). Experiment 02 or later.

---

## 3. The submission

### Folder layout

Everything experiment 01 uses lives in `experiments/experiment-01/`. Nothing is run from another experiment's folder, not even a notebook or file that is byte-identical to one there. Where experiment 00 already has something we need (its dev set, the sandbox code in its run notebook), experiment 01 gets its own copy, and that copy is what runs.

```text
experiments/experiment-01/
├── implementation-plan.md          this file
├── submission/                     the experiment 01 bundle
│   ├── agent.yaml
│   ├── eval_config.yaml
│   ├── configs/sampling.yaml
│   └── prompts/system.md
├── submit.ipynb                    builds and validates submission.zip from submission/
├── run-local.ipynb                 scorer-like sandbox; runs the bundle on a task list
├── dev-set-12.txt                  copy of experiment 00's 12 dev tasks, for the shakedown
├── dev-set-30.txt                  30 sound public tasks
├── select_dev_set_30.py
├── tools/
│   ├── trace_metrics.py            per-task metrics from a results folder
│   ├── classify_call_failures.py   sorts failed tool calls by cause
│   ├── heredoc_reference.py        reference version of the editor the prompt describes
│   └── tests/                      offline tests for the three scripts
├── reference/                      outside material, pulled 2026-11-05 through the Kaggle CLI
│   ├── budget-fit-system.md        Budget-Fit's prompt (verracodeguacas/gemma-4-agent-budget-fit-single-agent)
│   └── task_soundness.csv          Gluzdov's soundness audit of the 129 public tasks
│                                   (dataset dmitriigluzdov/gemma-4-task-soundness-and-local-results)
├── results.csv                     one row per run of this experiment (section 8)
└── results.md                      filled in as milestones complete
```

Each notebook's Kaggle dataset is uploaded from this folder alone, so the attached `submission/` and dev-set files are the ones committed here.

### File changes from experiment 00

| File | Experiment 00 | Experiment 01 |
| :--- | :--- | :--- |
| `agent.yaml` | `name: swe_baseline_agent`, 6 tools | `name: swe_budget_fit_agent`; tools unchanged |
| `configs/sampling.yaml` | `max_output_tokens: 16384` | `max_output_tokens: 8192`; temperature 0.2, `top_p` 0.95, thinking 4,096 and `include_thoughts: true` unchanged |
| `eval_config.yaml` | 60 s / 40 calls / 5 min / 60 turns | 240 s / 28 calls / 7 min / 80 turns |
| `prompts/system.md` | 6-step workflow | The draft from the report, section 6, copied unchanged |

`eval_config.yaml`:

```yaml
evaluation:
  timeout_seconds: 240
  max_tool_calls: 28
  max_time_minutes: 7
  max_turns: 80
```

`configs/sampling.yaml`:

```yaml
temperature: 0.2
top_p: 0.95
max_output_tokens: 8192
thinking_config:
  thinking_budget: 4096
  include_thoughts: true
```

### Prompt checks before freezing

The prompt is the report's draft. Before it goes into the zip, check it against the rules we have measured:

- [x] No literal shell commands, no code fences, no JSON-quoted argument values (745143, 746336).
- [x] No bracketed lists that the model could copy as an array argument (753973).
- [x] No request for visible status text next to tool calls (744844).
- [x] No "never do X" phrasing (746502). The draft has none; keep it that way through edits.
- [x] The call numbers (8, 12, 20) and the budget (28 calls, 7 minutes) match `eval_config.yaml`.
- [x] No longer than Budget-Fit's prompt (`reference/budget-fit-system.md`). Every call pays for the prompt, and section 6's projection assumes Budget-Fit speed. Measured 2026-11-05 on the report's draft: about 630 tokens against about 1,170 (characters ÷ 4; no Gemma tokenizer was at hand). Remeasure after any edit. Budget-Fit also declares the three graph tools, so its tool declarations cost more than our six as well.

---

## 4. Tasks

The order follows the report's rule: submit first, then gather evidence while the submission is queued.

### Phase 0: Submit (5 to 6 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 0.1 | Write the four files in `experiments/experiment-01/submission/` as in section 3 | Files committed |
| 0.2 | Run the prompt checks in section 3 | All boxes ticked |
| 0.3 | Download the current `HARNESS_README.md` from the competition data page and diff it against our 2026-10-06 copy. Look especially at budget fields, tool behaviour and the build checksums | Changes noted in `results.md`; any that affect this bundle fixed first |
| 0.4 | Write `submit.ipynb` in this folder. It writes the four files from `submission/` and validates them against the submission rules. The validator logic may be ported from experiment 00's submit notebook, but the notebook that runs is this one | The notebook builds `submission.zip` and every check passes |
| 0.5 | Record the zip's SHA-256 | In `results.md` and in the submission description on Kaggle |
| 0.6 | Submit | Kaggle shows the submission pending |
| 0.7 | Correct the 16,384 advice in `docs/harness-quick-reference.md` | Done 2026-11-05 (`73782c9`, `dbf01b9`) |

**Accepted risk.** The runtime gate in section 6 needs local L4 timing, which won't exist on day one. The day-one submission relies on outside evidence instead: Budget-Fit at 8 minutes has scored 10 times, and the `alexust` notebook projects 7 minutes at about 11.3 hours. Every later submission goes through the gate.

### Phase 1: Shakedown on 12 tasks (5 to 7 Nov)

A small run of the experiment 01 bundle. It tests the run notebook and gives the trace tools real output to be built against, before the 30-task run. It also checks that the causes the post-mortem blamed for experiment 00's 0.08 are gone.

| # | Task | Done when |
| :--- | :--- | :--- |
| 1.0 | **Copy the dev set.** Copy experiment 00's `dev-set.txt` to `dev-set-12.txt` | File committed |
| 1.1 | **Write `run-local.ipynb`.** Port the scorer-like sandbox and evaluator from experiment 00's run notebook. It takes the bundle in `submission/` and a task list | The notebook runs 1 task end to end |
| 1.2 | **Match local compaction to the scorer.** Experiment 00's run notebook set `compaction_interval=15`; the community measured interval 5, overlap 2, retention 5, threshold 14,336 (753225). Read the defaults in the wheelhouse's `swegemma` 0.2.11 and `adk_submission` 0.2.13 source, and use the scorer's values in `run-local.ipynb` | Values set from source, with the file and line noted in `results.md` |
| 1.3 | **Grader's pytest timeout.** Budget-Fit's notebook says `swegemma/harness/verification.py` reuses `timeout_seconds` as the grading timeout; staff say it is fixed at 300 s (743063, 748428). Read the source. Our 240 s is Budget-Fit's value, so this changes no setting, but it decides whether a slow test file can fail a correct patch | Answer, with file and line, in `results.md` |
| 1.4 | **Log compaction summaries.** The trace may not record them. Find the summariser call in the wheelhouse's google-adk 1.36.1 (`llm_event_summarizer.py`) and wrap it in `run-local.ipynb` to log each summary's text, the event range it replaced, its token count, and the prompt it was given. The prompt is what task 2.5 needs | Summaries and their prompts appear in the results folder for a test task |
| 1.5 | **Map the trace format.** Run one task end to end, then open its `traces/trace_<id>.json`, `logs/<id>.log` and result fields. For each metric in section 5 and each call-failure class, note where its data lives: stop reason, raw tool-call text before parsing, tool errors, text-only nudge turns, prompt token counts, compaction events. For anything missing, add logging to `run-local.ipynb` (as in task 1.4) or drop the metric | A field map in `results.md`, one row per metric. Tasks 2.3 and 2.4 are built against it |
| 1.6 | Run `run-local.ipynb` on `dev-set-12.txt`: the dev-set check, the full run and timing | `runs.jsonl` with 12 tasks; the dev-set check shows 0 resolved unfixed and 12 of 12 with reference patches |
| 1.7 | Label every failure with experiment 00's eight labels, plus `context-overflow` and `compaction-loss` (section 5) | Every failed task has one label |
| 1.8 | **Check the post-mortem's causes in experiment 01.** H1, overflow: no `context-error` stops. H2, budget: stop reasons, and the share of tasks hitting the cap. H3, pacing: first-edit call. H4, loops: longest repeat streak and malformed calls. H5, command timeout: count of `TimeoutExceeded` | One line each in `results.md`, with counts |

About 90 minutes of L4×4 time plus vLLM start-up.

### Phase 2: Tools and dev set (7 to 8 Nov)

Mostly CPU work. It can run on a laptop against the Phase 1 results.

| # | Task | Done when |
| :--- | :--- | :--- |
| 2.1 | **30-task dev set.** Read `reference/task_soundness.csv` and keep rows with `sound` = 1: 114 tasks (FastAPI 62, Rich 44, Requests 7, HTTPX 1). All 12 tasks of `dev-set-12.txt` are sound (checked 2026-11-05), so keep them and draw 18 more with `random.Random(0)` from the sorted sound IDs. Target per repo: FastAPI 16, Rich 11, Requests 2, HTTPX 1. Write `select_dev_set_30.py` in this folder | `dev-set-30.txt` committed; all 30 pass with reference patches and fail unfixed in our sandbox. A task that doesn't is replaced by the next draw, and the reason recorded |
| 2.2 | **OOD-45 survey, for experiment 02.** Experiment 01 no longer needs a check set: without a paired comparison there is nothing for it to settle. But experiment 02's paired runs will, and our sandbox can't grade it yet: its package table, per-repo wheel rules and Pygments calibration cover only the four public repos. Download `rodrigospalma/ood45-bugfix-split` and write down, without a GPU, its repos, task format, which wheels it ships, and what the sandbox would need per repo | A short list in `results.md` that experiment 02 can plan from. No grading in this experiment |
| 2.3 | **`trace_metrics.py`.** From a results folder, write one row per task with the metrics in section 5, reading the fields named in task 1.5's map | Matches a hand count on 3 Phase 1 tasks |
| 2.4 | **`classify_call_failures.py`.** Sort every failed or unparsed tool call into the classes in section 5. It needs the raw call text from before parsing; task 1.5 says whether the trace has it | Offline tests pass on hand-written examples of each class, including the 51-call `old_string` signature from 756051, and it runs on the Phase 1 results |
| 2.5 | **Do thoughts reach the summary?** Open question 8 in the report. Take a summary prompt logged by task 1.4 and check whether it includes the `thought=True` text parts | Yes or no in `results.md`. This decides whether the state-line idea is worth testing in experiment 02 |
| 2.6 | **`heredoc_reference.py`.** Write the editor the prompt describes, in about 10 lines: read the file, replace if the old text occurs exactly once and print `EDIT APPLIED`; print `ALREADY APPLIED` if the old text is gone and the new text is present; otherwise print `NOT FOUND` and change nothing. Test it with a trailing stray backtick | Tests pass. This proves the prose is implementable and gives the classifier its expected outputs. It is never shipped in the zip |
| 2.7 | **Heredocs in the local sandbox.** The subprocess sandbox rewrites `/tmp` and `/workspace` inside command text, including heredocs (750753). Run one heredoc edit through it and check the file changes as expected | Noted in `results.md`. If the rewrite breaks edits, fix the local sandbox, not the prompt: the scorer uses Docker |

### Phase 3: Local run on 30 tasks (8 to 10 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 3.1 | Run `run-local.ipynb` on `dev-set-30.txt` | 30 runs in the results folder. At up to 7 minutes of agent time plus setup and grading per task, this is about 4 hours plus start-up. If quota is short, run on TPU v5e-8 with vllm-tpu (750907), but take timing from L4 only |
| 3.2 | Run `trace_metrics.py` and `classify_call_failures.py` on the results | Tables in `results.md` |
| 3.3 | Label every failure | Every failed task has one label |
| 3.4 | Apply the expectation checks in section 7 | Pass or fall-short for each, in `results.md` |
| 3.5 | Read the trace of every failed task, and write one line on what went wrong | Lines in `results.md` |

### Phase 4: Timing and leaderboard (from 6 Nov, and 10 to 11 Nov)

| # | Task | Done when |
| :--- | :--- | :--- |
| 4.1 | From the Phase 3 runs, compute the projection in section 6 | Band recorded |
| 4.2 | Record the leaderboard score as a count of solved tasks, with the queue time | Row in `results.csv` |
| 4.3 | If the bundle hasn't changed, resubmit the same zip once to start measuring our own spread. Follow the band's action in section 6: green resubmits; amber resubmits only if no slower per task than Budget-Fit; red doesn't | Second draw recorded, or the reason it wasn't made |
| 4.4 | Choose experiment 02 from section 9 | Decision in `results.md` |

---

## 5. Measurements

### Per-task metrics (`trace_metrics.py`)

| Metric | Definition |
| :--- | :--- |
| `resolved` | All FAIL_TO_PASS and PASS_TO_PASS tests pass |
| `patch_nonempty` | The final patch changes at least one source file |
| `agent_seconds` | Agent phase only: from session start to `submit_patch` or a budget stop. Not grading |
| `stop_reason` | `submitted`, `time`, `calls`, `turns`, `nudge-limit` (4 text-only turns), `context-error`, `other` |
| `tool_calls` | Counted calls; `get_status` and `submit_patch` don't count |
| `first_edit_call` | Index of the first call that changes a source file, by any route (`edit_file`, `write_file` or a heredoc that printed `EDIT APPLIED`) |
| `malformed_calls` | Calls the parser couldn't read, plus calls rejected for a missing or unknown argument |
| `edit_file_failures` | `edit_file` calls that returned an error, over all `edit_file` calls |
| `heredoc_edits` | Heredoc edits, split by printed result: `EDIT APPLIED`, `ALREADY APPLIED`, `NOT FOUND`, none |
| `repeat_streak` | Longest run of identical consecutive calls |
| `compactions` | Number of compaction events |
| `max_prompt_tokens` | Largest prompt sent to the model |
| `test_runs` | `run_command` calls that ran pytest |

The headline numbers to compare across experiments: resolution rate, patch rate, median `first_edit_call`, share of tasks with a first edit by call 12, malformed rate per call, `edit_file` failure rate, compactions per task, and p95 `agent_seconds`.

### Call-failure classes (`classify_call_failures.py`)

From the parser mechanism we reproduced offline (report, section 11, item 3):

| Class | Signature |
| :--- | :--- |
| `bad-string-close` | A string value ends in a backtick and the next argument's name appears inside a key or value; for example a `new_string` that contains `old_string:` |
| `plain-quoted` | An argument value starts with a plain JSON quote and is cut at its first comma |
| `unparsed` | No tool call was recovered; the turn became a text-only nudge |
| `applied-then-bash-error` | A heredoc printed `EDIT APPLIED`, then bash exited with a syntax error |
| `array-for-string` | An array value where the schema wants a string. Count it even when the server survived: it is the hang risk |
| `other` | Anything else, kept with the raw text for reading |

### Extra failure labels

Experiment 00's eight labels, plus two that the evidence says we need:

| Label | Meaning | Evidence |
| :--- | :--- | :--- |
| `context-overflow` | The model call was rejected for prompt plus output over 32k | `stop_reason`, logs |
| `compaction-loss` | After a compaction the agent redid or undid work it had done, visible in the diff or the calls | Summary texts, calls after each compaction |

When two labels apply, use the earlier cause in the trace.

---

## 6. Timing gate

Only Kaggle L4×4 timing counts, one task at a time (747857).

**Projection for 120 tasks:**

```text
hours = (vLLM start-up + Σ min(agent_seconds, 420) × 120 / n + 30 × 120) / 3600
```

- Use the measured start-up from our own run. If it isn't measured, use 743 s, the top of the normal range (747519).
- `agent_seconds` is the agent phase only. The grading phase is outside the 12 hours (743663).
- 30 s per task is the setup and overhead allowance (746250).
- Public-repo tasks may be faster or slower than hidden ones. Treat the projection as ±0.5 h.

| Band | Projection | Action |
| :--- | :--- | :--- |
| Green | ≤ 11.0 h | Submit |
| Amber | 11.0 to 11.5 h | Submit only if no slower per task than Budget-Fit. Look for time savings first |
| Red | > 11.5 h | Don't submit. Find the cause before touching the cap: calls slower than expected, more test runs, longer thinking |

Also record mean, median and p95 `agent_seconds`, the share of tasks that hit the 7-minute cap (Budget-Fit: about 25%), and the share that end with a patch (about 78%) (750974).

Re-project after any change that makes calls slower: more thinking, an adapter, a longer prompt, or more test runs.

---

## 7. Expectation checks

Experiment 01 is already submitted, so these checks don't decide whether to submit it. They show whether each mechanism it adds is working, and each check that falls short points to an experiment 02 candidate in section 9.

| # | Check | Expected | Source of the expectation |
| :--- | :--- | :--- | :--- |
| 1 | `context-overflow` failures | 0 | The 8,192 output cap (747791, 749198) |
| 2 | Tasks with no source edit | 15% or fewer | The edit deadline cut no-edit tasks from 38% to 12% (749198) |
| 3 | Tasks with a first edit by call 12, among tasks with an edit | Two thirds or more | 749198 |
| 4 | Patch rate | 75% or more | Budget-Fit: about 78% (750974) |
| 5 | Tasks that hit the 7-minute cap | 30% or fewer | Budget-Fit: about 25% (750974) |
| 6 | `edit_file` failure rate | Well under 43% | 747923 |
| 7 | Heredoc edits with no printed result | Under a quarter | Our risk threshold (section 10) |
| 8 | `array-for-string` calls | 0 | The hang risk (753973) |
| 9 | Resolved | About 9 of 30 | Budget-Fit solved 9 of 31 sound tasks in Gluzdov's paired run. A different task set, so a loose reference only |

Experiment 01 becomes the base for experiment 02 whatever these show: it is the configuration with 10 scored draws behind it. A shortfall changes what experiment 02 tries, not the base.

Without a local run of experiment 00 we can't credit gains to individual changes. The checks don't need that: they ask whether each mechanism works, which is what choosing experiment 02 needs. Paired comparisons start in experiment 02, which runs its own copy of the experiment 01 bundle against its variant.

---

## 8. Records

**`experiments/experiment-01/results.csv`**: one row per run of this experiment, local or leaderboard.

| Column | Example |
| :--- | :--- |
| `date` | 2026-11-09 |
| `experiment` | 01 |
| `where` | `local-l4`, `local-tpu`, `leaderboard` |
| `bundle_sha256` | First 12 characters |
| `task_set` | `dev-30`, `dev-12`, `ood-45`, `public-58` |
| `n_tasks`, `resolved`, `patch_rate` | 30, 9, 0.80 |
| `mean_s`, `p95_s`, `projected_h` | Agent phase only |
| `median_first_edit`, `malformed_rate`, `edit_file_fail_rate`, `compactions_per_task` | From `trace_metrics.py` |
| `queue_hours` | Leaderboard only |
| `notes` | Free text |

**`experiments/experiment-01/results.md`**: the filled-in tables (metrics, failure labels, call-failure classes, timing band, expectation checks, failure notes) and the answers to the open checks (tasks 0.3, 1.2, 1.3, 1.5, 1.8, 2.2, 2.5, 2.7).

Commit results folders' summaries, not the raw traces. Keep the raw traces as Kaggle notebook outputs, linked from `results.md`.

---

## 9. Choosing experiment 02

From the report, section 6. Pick by the largest failure label in experiment 01's local run, and by the checks in section 7 that fell short:

| Largest failure | Experiment 02 |
| :--- | :--- |
| `budget-exhausted` or never edited | Thinking 2,048 against 4,096; batched candidate listing; edit deadline at call 10 |
| `incomplete-fix` or `regression` | Contract-copy and twin-fix instructions; read neighbouring tests |
| Malformed or repeated calls | Make the heredoc the only multi-line route; shorter prompt; the editor in prose against one literal template |
| `compaction-loss` or `context-overflow` | Smaller reads, `head` limits, fewer turns; the state line in the thinking, if task 2.5 found that thoughts reach the summary |
| `wrong-location` | Candidate listing before reading (747980) |

---

## 10. Risks

| Risk | Effect | Mitigation |
| :--- | :--- | :--- |
| The day-one submission runs past 12 hours | Score 0, a lost day | Accepted on outside evidence (section 4, Phase 0). If it happens, the next submission goes to 6 minutes until local timing exists |
| Local compaction differs from the scorer's | Local results don't transfer, especially compaction counts | Task 1.2, before any agent run |
| The model writes the heredoc wrongly, so the prose description fails | More failed edits than with `edit_file` alone | `heredoc_edits` with no printed result counts this. If it is over a quarter of heredoc edits, experiment 02 tests one literal template |
| No local baseline | We can't tell which change did the work | Accepted; the checks in section 7 test each mechanism directly. Pairing starts in experiment 02 |
| A newer harness build changes behaviour | Wrong assumptions | Task 0.3; record build checksums with every run |
| GPU quota runs short | Phase 3 slips | TPU v5e-8 for resolution numbers; L4 only for timing |
| One bad leaderboard draw | Wrong conclusions | Count tasks, not decimals; resubmit unchanged before changing anything |
| The array-argument hang | Every later task scores 0 | No array tools, no bracketed lists in the prompt; count `array-for-string` in local traces |

---

## 11. Checklist

- [x] 0.1 to 0.5: files written, prompt checked, README diffed, zip built and validated, SHA-256 recorded
- [x] 0.6: submitted
- [x] 0.7: quick reference fixed
- [x] 1.0 to 1.8: dev set copied, `run-local.ipynb` written, compaction matched, grading timeout read from source, summaries logged, trace format mapped, 12-task shakedown run, failures labelled, post-mortem causes checked
- [x] 2.1 to 2.7: 30-task dev set, OOD-45 surveyed, metrics extractor, call-failure classifier, thoughts-in-summary check, heredoc reference, sandbox heredoc check
- [x] 3.1 to 3.5: 30-task run, metrics, labels, expectation checks, failure notes
- [ ] 4.1 to 4.4: timing band, leaderboard count, resubmission, experiment 02 chosen
