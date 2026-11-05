# Harness Quick Reference

A summary of `data/HARNESS_README.md`, Sections 1 to 10, with the lessons from walking through it. For current rules that changed after the README snapshot, see [working-notes.md](working-notes.md).

---

## 1. Architecture

Three libraries work together:

| Package | Job |
| :--- | :--- |
| `adk-submission` | Compiles the YAML submission into an agent tree without running any of our Python. Starts the vLLM model server |
| `adk-eval-core` | Shared building blocks: sandboxes, the `edit_file` matching engine, token tracking, retries, traces |
| `swegemma` | The SWE-bench harness: runs both phases, provides the 9 tools, builds the prompt, extracts and grades the patch |

Flow: submission → validate → compile → agent talks to the model server (`:8000/v1`) and calls tools → tools run in Container A → the diff goes to Container B → pytest → score.

## 2. Submission contract

- **YAML only.** No `agent.py`. Everything is declared and resolved against fixed registries of tools, models, skills and callbacks.
- **Layout:** exactly one root config (`agent.yaml`, `agent.yml`, `root_agent.yaml` or `root_agent.yml`). Optional: `eval_config.yaml`, `configs/`, `prompts/`, `sub_agents/`, `adapters/`, `skills/`.
- **`!include path`:** `.md`/`.txt` load as text, and `.yaml` is parsed. Paths are relative to the including file. No absolute paths, no `..`, and no symlinks out of the submission.
- **Agent types:** `LlmAgent` (the default), `SequentialAgent`, `ParallelAgent`, and `LoopAgent` (max 500 iterations).
- **Key `LlmAgent` fields:** `name`, `model`, `adapter`, `instruction`, `description`, `tools`, `sub_agents`, `skills`, `output_key`, `include_contents`, `generate_content_config`.
- **Size limit:** under 3 GiB unpacked, adapters included. Other structural limits are generous.
- **Allowed file types:** `.yaml`, `.yml`, `.md`, `.txt`, `.py` (skill scripts only), `.json`, `.safetensors`. Pickle weights (`.bin`, `.pt`) are rejected.
- **Generation config:** `max_output_tokens` and `thinking_budget` are each at most 32,768. You can't set `tools`, `system_instruction`, `http_options`, `safety_settings` or `response_schema` there.
- **Thinking on vLLM:** use `thinking_budget` with `include_thoughts: true`. Don't use `thinking_level`.

## 3. Models and hardware

- **Hardware:** 4× NVIDIA L4 (96 GB VRAM total). vLLM uses tensor parallel 4 and `max_model_len = 32768`.
- **Allowed models:** `gemma-4-31b-it-qat-w4a16-ct`, `gemma-4-12b-it-qat-w4a16-ct`, `gemma-4-e4b-it-qat-w4a16-ct`, `gemma-4-e2b-it-qat-w4a16-ct`.
- **Single-model rule:** every agent and sub-agent declares the same base model, or the submission is rejected.
- **LoRA adapters:** put them in `adapters/<name>/` (`adapter_config.json` + `adapter_model.safetensors`) and reference them with `adapter: <name>`. Different agents can use different adapters. Max rank is 128. Train against the unquantized variant.
- **Adapter size (31B, all linear layers):** r16 ≈ 110–220 MB, r64 ≈ 450–900 MB, r128 ≈ 0.9–1.8 GB. Smaller models give smaller adapters.

## 4. Two-phase evaluation

```
Container A (agent works)                Container B (grader)
setup → baseline commit                  fresh setup → eval_baseline commit
agent loop with tools                    apply patch (4 tries)
diff = agent_patch      ───────────►     reset test files → add hidden test_patch → pytest
```

- **Sandbox:** no network, 4 GiB RAM (exit code `137` means out of memory), 2 vCPUs, working directory `/workspace`.
- **Setup steps:** wheels → repo snapshot at `base_commit` → git exclude list → editable install → test deps → `pytest.ini` + `conftest.py` → `baseline` commit.
- **No future history:** commits after `base_commit` don't exist, so `git log` can't reveal the fix.
- **The baseline is the "before" photo.** The patch is the diff against it.
- `pytest.ini` and `conftest.py` are committed in the baseline, so editing them shows up in the diff.

## 5. How the harness talks to the agent

- **Session state:** `{problem_description}` is always available in instructions, and `{hints}` only sometimes. Sub-agents can use them too.
- **First message (written by the harness):** task, hints, budgets, environment rules, standard instructions, graph tools (if available and declared), and a repo tree of up to 200 entries. It only mentions tools the agent has declared.
- **Loop:** the agent keeps taking turns. A turn without a tool call increments a counter, and a turn with one resets it. **4 idle turns in a row ends the session.**
- **Nudges:** the harness sends one of three messages, for a cut-off tool call, thinking that hit the token limit, or a plain stop without submitting.
- **Tool errors don't crash the task.** Unknown tools and exceptions come back to the model as error dictionaries.
- **`submit_patch()` is final.** The loop ends once that turn finishes, and later edits don't count.

## 6. The 9 tools

| Tool | Costs a call | Notes |
| :--- | :---: | :--- |
| `run_command` | Yes | Bash in `/workspace`. Output cut at 5,000 chars. A non-zero exit returns `status: "error"` with output in `details`. A timeout fails only that command |
| `submit_patch` | **No** | Works even at 0 calls left. Check `files_changed` |
| `get_status` | **No** | Budget dashboard |
| `read_file` | Yes | Max 150 lines **or** 10,000 chars per call. Grep first, then read a narrow range |
| `edit_file` | Yes | Find and replace with exact → flexible-whitespace → regex matching. Must match exactly once unless `allow_multiple` is set |
| `write_file` | Yes | Creates or overwrites a whole file. Use it for new files only |
| `get_code_neighbors` | Yes | Callers and callees of a symbol |
| `search_similar_code` | Yes | Takes a **symbol name**, not English |
| `get_code_subgraph` | Yes | How a list of symbols connect |

- Paths are relative to `/workspace`, and `..` is rejected.
- A `budget_warning` field appears when 10 or fewer calls remain.
- The graph tools only work if graph data exists for the repo.

## 7. Budgets and context

Set in `eval_config.yaml` under `evaluation:`:

| Key | Default | Sample submission |
| :--- | :--- | :--- |
| `max_time_minutes` | 60 | **1** |
| `max_tool_calls` | 100 | **10** |
| `max_turns` | 500 | 50 |
| `timeout_seconds` (per command) | 300 | 60 |

- **Don't keep the sample values.** They're a smoke test.
- **Fixed, not configurable:** Phase 2 pytest timeout of 300 s, output cap of 5,000 chars, and the `read_file` caps of 150 lines and 10,000 chars.
- **Setup time doesn't count** against `max_time_minutes`.
- **The real time limit is 12 hours** for about 120 tasks, including setup. That's about 6 minutes per task if tasks run one at a time.
- **Turn vs. tool call:** a turn is one model decision, and it can make zero or more tool calls.
- **Context window:** 32,768 tokens shared by prompt, history, thinking and output.
- **Compaction:** once history passes about 14k tokens, older events are summarised and the last 5 kept as they were. Exact early details can be lost.
- **Automatic extras:** prompt caching, and up to 5 retries with backoff on server errors.

## 8. Patch extraction and grading

- **Packing:** `git add -N .` then `git diff`. The `-N` flag includes **new files**. Without it, a new module would be missing. The catch is that stray files in `/workspace` get included too.
- **Protected files are stripped from the patch:** `test_*.py`, `*_test.py`, `.py` files under `tests/`, `test/` or `testing/`, plus `conftest.py`, `pytest.ini`, `.pytest.ini`, `pyproject.toml`, `tox.ini`, `setup.cfg`, `sitecustomize.py`, `usercustomize.py`, `_swegemma_stubs.py` and `*.pth`.
- **Fallback:** if the agent never submits, the diff is still taken and graded, as long as it's not empty.
- **Phase 2:** fresh repo → strip protected files again → apply the patch (4 methods; if all fail, the score is 0) → reset test and config files → apply hidden `test_patch` → strict pytest.
- **Resolved** means exit code 0, a JUnit report with more than 0 passed, 0 failures and 0 errors, and **every** required test passed and **not skipped**.
  - **FAIL_TO_PASS:** the bug is fixed.
  - **PASS_TO_PASS:** nothing else broke.
- **Score** = resolved tasks ÷ total tasks. All or nothing per task.

## 9. Local CLI and outputs

```bash
swegemma eval --tasks tasks.jsonl --snapshots-dir snapshots \
  --submission-dir <dir> --results-dir results/<run> \
  --sandbox docker --max-tool-calls N --max-time-minutes N --concurrency N
```

| Flag | Use |
| :--- | :--- |
| `--task-id` / `--task-ids` | Debug one or a few tasks |
| `--skip-agent-patch` | Run the hidden tests on unfixed code. FAIL_TO_PASS should fail |
| `--shard-index k --num-shards M` | Split tasks across machines (`task_idx % M == k`). Use a separate results dir per shard |
| `--sandbox subprocess` | No Docker available |

**Match the CLI budgets to `eval_config.yaml`,** or local scores will look better than real ones.

| Output | Answers |
| :--- | :--- |
| `summary.json` | Overall rate and per-repo breakdown |
| `task_results.jsonl` | One line per task |
| `patches/<id>.patch` | What the agent changed |
| `test_outputs/<id>.log` | Why grading failed |
| `logs/<id>.log` | Readable transcript |
| `traces/trace_<id>.json` | Everything, for scripts |

**Debug order:** summary → task_results → patch (empty, wrong file or junk?) → test output (apply failed, FAIL_TO_PASS or PASS_TO_PASS failure, or timeout?) → log → change one thing → rerun with `--task-id`.

## 10. Best practices

1. **Small edits, capped thinking.** Use `thinking_budget: 4096` with `max_output_tokens: 8192`. The README suggests 16,384, but that leaves only 16k of the 32k context for the prompt and history, and requests past it are rejected and the task is lost (see [the experiment 00 post-mortem](../experiments/experiment-00/post-mortem.md)). Never rewrite big files with `write_file`.
2. **Edit multi-line or tricky text through `run_command`.** `edit_file` is fine for a one-line change. For anything longer, or text with quotes, backticks or docstrings, use a short `python3` heredoc that replaces the old text only if it occurs exactly once. In one study 43% of `edit_file` calls failed, against 11% for the heredoc route (747923). When Gemma closes a string with a backtick, vLLM's parser swallows the next argument, so `old_string` goes missing and identical retries fail the same way (756051). A one-argument tool can't lose an argument.
3. **Don't touch `pytest.ini` or `conftest.py`.** Edits to them are stripped, and a fix that depends on them passes in A and fails in B.
4. **Scratch files go in `/tmp`.** Anything new in `/workspace` ends up in the patch.
5. **Use one flat agent.** A single agent solved 27 of 70 against 16 for a two-agent design (Gluzdov notebook), and scout or reviewer sub-agents share the same clock and call counter. Keep context small with narrow greps and line-ranged reads instead.
6. **Submit last.** Explore → edit → test → clean up → `submit_patch()`. It's free and final.

### Common mistakes

- Keeping the sample's 1-minute and 10-call budgets
- Setting `max_output_tokens` to 16,384 or more, which leaves too little room for the prompt and history
- Setting a huge `thinking_budget`, which causes cut-off tool calls
- Reading a file from the top instead of grepping first
- Fixing the bug in `pyproject.toml` or `setup.cfg`, where the change gets stripped
- Making a test skip instead of pass, which counts as a failure
- Making the fix slow, so the 300 s Phase 2 limit fails the task
- Running tests after `submit_patch()`, which is too late
