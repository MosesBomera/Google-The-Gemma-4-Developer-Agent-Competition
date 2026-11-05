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
| Notebook version | [`bomera/experiment-01-make-the-submission`](https://www.kaggle.com/code/bomera/experiment-01-make-the-submission) version 1, pushed with `kaggle kernels push` using `kernel-metadata.json` from this folder |
| Hash check | The zip from the Kaggle run has SHA-256 `1b0385d9c574…`, the same as the local build |
| Description | `exp01 sha256:1b0385d9c574 \| Budget-Fit baseline: 8192 out, 240s/28 calls/7 min/80 turns, paced prose prompt` |
| Queue time | |
| Score (solved of 58) | |

This used the last submission slot for 2026-11-05.
