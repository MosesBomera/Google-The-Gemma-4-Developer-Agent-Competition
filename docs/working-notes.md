# Working Notes: Gemma 4 Developer Agent Competition

**Last updated:** 2026-10-13

Our own running summary of the rules and constraints as they currently stand. Where the official docs disagree with each other, the newest official statement wins and the conflict is listed in [Stale statements in the docs](#stale-statements-in-the-docs). Official changes are tracked in the [Changelog](#changelog) at the bottom.

Sources:
- `data/HARNESS_README.md` (harness reference, snapshot from 2026-10-06)
- `docs/overview.md` (competition overview page, snapshot from 2026-10-06)
- `docs/dataset-description.md` (data page, snapshot from 2026-10-06)
- `docs/note-on-added-variant-support.md` (staff post plus follow-up reply)

---

## Current constraints

### Model

| Item | Current rule | Source |
| :--- | :--- | :--- |
| Allowed base models | `gemma-4-31b-it-qat-w4a16-ct`, `gemma-4-12b-it-qat-w4a16-ct`, `gemma-4-e4b-it-qat-w4a16-ct`, `gemma-4-e2b-it-qat-w4a16-ct` | Staff post |
| Mixing variants | Not allowed. Every agent and sub-agent uses the same variant | Staff post |
| Adapters | Different LoRA adapters per agent are allowed. `.safetensors` only, in `adapters/<name>/` | Staff post, README 3.4 |
| Training base for LoRA | Train against the unquantized variant from the Gemma 4 model page | Staff reply |
| Server adapter limits | `max_loras = 8`, `max_lora_rank = 128` | README 3.1 |

### Scoring conditions

These are the same for every variant (staff reply: "everything is the same").

| Item | Current rule | Source |
| :--- | :--- | :--- |
| Hardware | 4x NVIDIA L4, 96 GB VRAM total | README 3.1 |
| Total time | 12 hours to submit patches for all tasks. Includes sandbox setup, excludes patch validation | Overview |
| Per-task budgets | Optional, set in `eval_config.yaml` | Overview, README 7.1 |
| Context window | 32,768 tokens per model call (prompt + reasoning + output). Stated for 31B | README 3.1 |
| Sandbox | Offline, 4 GiB RAM, 2 vCPUs per container | README 4.1 |
| Tool execution | Tool calls run sequentially, even under `ParallelAgent` | Staff post |

### Submission

| Item | Current rule | Source |
| :--- | :--- | :--- |
| Format | `submission.zip` with `agent.yaml` at the root | Overview, README 2.2 |
| Size | Under 3 GiB unpacked, adapters included | README 2.4 |
| Code | Declarative YAML only. No Python agent entrypoint | README 2.1 |
| `!include` paths | Relative to the directory of the file containing the tag. No traversal outside the submission | Overview |
| Tools | Only the 9 harness tools, plus sub-agents wrapped as `agent_tool` | Overview |
| Skills | Directory with `SKILL.md` (frontmatter `name:`). Scripts run via `run_skill_script` inside the task's sandbox container and count against the time budget. Resources read via `load_skill_resource` | Overview |

### Test set and metric

| Item | Current rule | Source |
| :--- | :--- | :--- |
| Metric | Resolution rate: fraction of tasks whose validation tests pass. Pass/fail per task, no partial credit | Overview, README 8.2 |
| Public training tasks | 129, with reference `patch` and `test_patch` included | Data page |
| Hidden test set | About 120 tasks, split evenly between public and private leaderboard | Data page |
| Test set origin | Curated from private repositories | Data page |
| No patch produced | Recorded as `NO_PATCH` in `submission.parquet` | Data page |

### Dates

| Date | Milestone |
| :--- | :--- |
| 2026-11-12 | Paper track deadline (optional) |
| 2026-11-25 | Entry and team merger deadline |
| 2026-12-02 | Final submission deadline |

All at 11:59 PM UTC.

---

## Stale statements in the docs

Places where our local copies of the official docs no longer match the current rules.

| Location | What it says | Current rule |
| :--- | :--- | :--- |
| `docs/overview.md`, "Model Selection and LoRA Adapters" | Only `gemma-4-31b-it-qat-w4a16-ct` is supported | Four variants are allowed |
| `data/HARNESS_README.md` 3.1 and 3.2 | `ALLOWED_MODEL_NAMES` contains only the 31B model; smaller variants are "local CLI evaluation only" | Four variants are allowed |
| `data/HARNESS_README.md` 3.4 | Adapter size table | Figures are for 31B. Smaller variants give smaller adapters |

---

## Our reading

Inferences of ours, not official statements. Verify before relying on them.

- **The 12-hour limit is the binding time constraint, not the 60-minute per-task default.** With about 120 tasks, 12 hours is an average of 6 minutes per task if tasks run one at a time. We don't know whether Stage 1 inference runs tasks concurrently on the scoring machine.
- **Smaller variants trade capability per step for more steps.** They are faster and cheaper to fine-tune, but scored on the same hardware and the same 12 hours.
- **The test repositories are private, so they differ from the training repositories** (`fastapi`, `rich`, `requests`, `httpx`). Anything tuned to those specific codebases may not transfer.

## Open questions

- Does Stage 1 inference run tasks in parallel on the scoring machine, and if so how many at once?
- Is the context window 32,768 tokens for the smaller variants too? The staff reply says "everything is the same" but was answering about hardware, time limit, and budgets.
- What happens when the 12 hours run out: are finished patches kept, or does the submission fail?
- Has the dataset's `HARNESS_README.md` been updated since our 2026-10-06 copy?

---

## Changelog

Official changes only, newest first.

### 2026-10-11: Smaller Gemma 4 variants allowed

Source: [Kaggle discussion 748287](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/748287), Ryan Holbrook (Kaggle Staff). Post and replies read "2 days ago" when captured on 2026-10-13.

- Added three permitted models alongside 31B: `gemma-4-12b-it-qat-w4a16-ct`, `gemma-4-e4b-it-qat-w4a16-ct`, `gemma-4-e2b-it-qat-w4a16-ct`.
- Variants cannot be mixed within a submission. Different adapters per agent remain allowed.
- Stated that tool calls execute sequentially even when `ParallelAgent` makes concurrent model calls.

Follow-up reply in the same thread:

- Asked whether smaller variants are scored under the same conditions as 31B (same 4x L4 hardware, same 12-hour total limit, same per-task budgets from `eval_config.yaml`). Answer: "Yes, everything is the same."
- Asked which base weights to train LoRA adapters against. Answer: "The unquantized variants are on the same page: Gemma 4."

### 2026-09-23: Competition start

Baseline rules as captured in `docs/overview.md`, `docs/dataset-description.md`, and `data/HARNESS_README.md`. Only `gemma-4-31b-it-qat-w4a16-ct` permitted.
