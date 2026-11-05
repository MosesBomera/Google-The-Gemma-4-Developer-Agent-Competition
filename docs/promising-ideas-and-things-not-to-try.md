# Promising Ideas and Things Not to Try

**Last updated:** 2026-11-05

A digest of everything the community and the hosts have published about this competition, sorted into what looks worth trying and what has already failed. Use it before planning an experiment: check whether the idea has been tested, and what happened.

## How this was compiled

- **Discussions:** all 306 topics in the competition forum (about 1,000 comments), downloaded through the Kaggle CLI on 2026-11-05 and read in full. That includes every one of the 86 comments by Kaggle staff and hosts.
- **Notebooks:** all 432 public notebooks, pulled through the CLI. Every one was scanned automatically for its declared budgets, sampling, structure and score claims. About 40 with original analysis or results were read in full. The rest are mostly forks of the same recipe: 109 contain a prompt, and only 87 of those prompts are distinct. See [Public notebooks](#public-notebooks).
- **Earlier sources:** the public repos and blogs listed in [way-forward-report.md](../experiments/experiment-00/way-forward-report.md#sources).

Thread numbers like (747168) refer to `https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/<number>`. Results are as reported by their authors unless marked **staff**. Most local results are single runs, and one run moves by 1 to 2 tasks on 58, so treat small differences as noise.

---

## 1. The ten things that matter most

1. **The harness and the clock set the ceiling, not the model.**
   - Run through the same harness and config, DeepSeek V4 Pro and Qwen3.6-27B solved only 4 to 5 more tasks than Gemma 4 31B, out of 124 (747168).
   - Of 60 tasks Gemma failed twice, the two stronger models together solved 10. Distilling a stronger teacher can only add a little.
2. **Gemma finds the right file. It fails by fixing it wrongly or never committing to an edit.**
   - In one team's 41 failures: 18 edited within 20 lines of the reference fix but got it wrong, 11 opened the right file and never edited, and only 2 never found the file (751596).
   - The median call at which the right file first appears is 2.
3. **Prompt wording barely changes the solve rate.**
   - An empty system prompt solved 43 of 129, against 44 for a full prompt (747857).
   - Six prompt and thinking variants all landed within noise (750907).
   - Rules hold until a run goes wrong, then the model ignores them (745774).
   - Most of a prompt's value is hygiene (no edited tests, no stray files) and pacing.
4. **Configuration matters much more than wording.**
   - Thinking off: 23/129, against 51 with it on.
   - `include_thoughts: false`: 35, against 51 (746250).
   - Cutting tool calls from 50 to 25: 14 fewer tasks.
   - `max_output_tokens: 16384`: context overflow (747791, 749198).
5. **A context overflow ends the task, and may lose the patch.**
   - In the 0.2.7 harness the error skipped the step that saves the working-tree diff: 44 of 44 overflowed sessions had empty patches, 14 of them after a successful edit (744692, 745977).
   - About 12% of sessions overflowed with the standard settings.
   - One notebook reports that later builds keep the patch on errors (zhukovoleksiy); no staff statement confirms it. Either way the task stops early.
6. **Compaction destroys what the agent has done.**
   - The summariser reads only the text parts of the history and drops every tool call and tool result (754783, 747186).
   - After compaction the agent believes nothing has been done yet, and starts over or loops.
   - So keep each task's history under the 14,336-token threshold.
7. **`edit_file` fails often, and for reasons outside the agent's control.**
   - One study: 43% of `edit_file` calls failed (747923). Another: 105 of 524 edit and write calls were rejected (748323).
   - Typical cause: Gemma closes a string with a backtick instead of the `<|"|>` token. vLLM's parser ends a string only at the next `<|"|>`, so it swallows the next argument's name, and that argument's value becomes a key. `old_string` goes missing, and the model resends the identical broken call, up to 51 times (756051). We reproduced this offline on 0.19.1's parser.
   - Only arguments after the badly closed one are lost. A single-string heredoc in `run_command` can't lose an argument; at worst it gains a trailing backtick.
8. **LoRA has not beaten the base model for anyone who has published.**
   - Tried and tied or lost: teacher SFT (Qwen3-Coder-480B, DeepSeek V4 Flash), rejection-sampling on Gemma's own successful runs, gold-patch SFT, and E4B SFT (751596, 750713, 753793, 750961, 755677).
   - Adapters also make each call 11 to 29% slower, which forces a smaller budget.
   - One adapter scored 0.17, the same as that team's base.
9. **The public leaderboard is noisy and sometimes broken.**
   - It has 58 tasks (743506), so one task is 0.017.
   - Repeated runs of one config differ by about 2 tasks (753524).
   - The most-run public config (Budget-Fit) averages 10.0 of 58 (0.17) over 10 submissions, with a range of 8 to 11. The "0.24" files drew 7 and 9 when resubmitted (Dariush Afshar and Dmitrii Gluzdov notebooks). Displayed scores of 0.22 to 0.24 are good draws of configs that average about 0.17.
   - Infrastructure failures have turned a 0.18 package into 0.01 (750521), and blank or 0.00 scores into errors (751339).
   - Never conclude anything from a single submission.
10. **Going past 12 hours scores nothing** (743063, staff).
    - All ~120 tasks run one after another in a single run. The 12 hours include vLLM start-up and exclude patch validation (745805, 743663, staff).
    - Hosted runs of 8-minute configs take 8.9 to 11.9 hours. Keep a margin.

---

## 2. Promising ideas

Ranked by expected value per unit of effort. "Evidence" is what has been measured; "status" is whether anyone has scored it hosted.

| # | Idea | Evidence | Status | Threads |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Use the known-good budget shape.** `max_output_tokens` 8,192, thinking on (2,048 to 4,096) with `include_thoughts: true`, 28 to 32 calls, cap 5.5 to 7 min, `max_turns` around 80, command timeout 120 to 240 s | Scores 0.15 to 0.24 hosted repeatedly. Every listed deviation costs tasks or risks timeouts | Proven | 746250, 747857, 751872, Budget-Fit notebooks |
| 2 | **Edit with a single-string tool.** Use a `python3` heredoc (search/replace with an assertion) through `run_command` for any multi-line edit, or for edits containing quotes, backticks or docstrings | Edit failures fell from 43% to 11% (robust-edit). Removes the "missing `old_string`" loops and the silent file corruption. No score change in a 16-task sample, but it saves calls and time | Measured locally | 747923, 755172, 756051, 747168 |
| 3 | **Keep the context small.** Grep with context lines instead of full reads; give `read_file` both line numbers; never restate a file; cap command output with `head`; no graph tools | Avoids compaction, which wipes progress, and overflow, which loses the patch. One 754-line file was read 6 times and never fully seen; restating a file cost 104 s once | Mechanism measured | 754783, 744692, 755291, 745977 |
| 4 | **Describe commands in prose, not as literal examples.** Tell the model how to do something instead of "don't X" | With literal shell examples in the prompt, 31% of calls at failure points came out as malformed tool names such as `call:grep`, against 5% with prose (745143). "Don't X" makes X more likely (746502) | Measured on replays | 745143, 746502, 755289 |
| 5 | **Edit early, by call 10 to 12.** | Solve rate by first-edit position: 66% by call 12, 33% for calls 13 to 20, 24% later (749198). No-edit tasks fell from 38% to 12% with an edit deadline. Caveat: forcing an edit turns some hesitation into wrong edits | Proven in Budget-Fit | 749198, 752848, 751596 |
| 6 | **Thinking at 2,048 instead of 4,096.** | Same quality (50 against 48 of 129; 10/21 against 10/21) for less time per call. Thinking must stay on, and `max_output_tokens` must leave room above the thinking budget | Local only | 746250, 755066 |
| 7 | **Temperature 1.0, `top_k` 64, `top_p` 0.95** (the model card's defaults) | Mild local gains: +3 of 129 (746250), +4 of 31 (747696). Others saw no difference (755066), and one saw more loops at 0.7 (745774) | Mixed; A/B it | 746250, 747696 |
| 8 | **List candidate files before reading any.** Count grep hits for several issue tokens and sort | Covers about twice as many tasks as reading the first grep hit. The first hit is a right file only 30% of the time; grep plus BM25 top-5 reaches 61% | Model-free study; unscored | 747980, 746250 |
| 9 | **Match the repo's names and messages.** Read the tests beside the code; reuse naming and error-message conventions | 12 of 43 failures in one run needed names or wording not in the issue (748482). The hidden set was screened for this (743817, staff), so it will be less common there | Hypothesis | 748482, 745855 |
| 10 | **Leave time-boxed headroom for verification.** One targeted test file with `-x -q`; never the whole suite | Agents can run pytest in the sandbox (748428, staff). But an extra full-file test step pushed one submission past 12 hours (752017) | Mechanism known | 748428, 752017 |
| 11 | **Free evaluation compute.** Gemma 31B on Kaggle TPU v5e-8 with vllm-tpu matches GPU results (21 against 21 to 22 of 51) | Saves L4 quota for submissions | Reported | 750907 |
| 12 | **Better local evaluation sets.** OOD-45 (45 post-release fixes, statements rewritten as user reports), FreshSWE-Py (663 tasks from 33 repos), a sandbox where reference patches pass on 127 of 129 public tasks | Public-task scores don't predict the leaderboard (751973, 744319) | Available | 750573, 751707, 751487 |
| 13 | **E4B in the second final slot, for the small-model bonus** ($10,000) | The small-model board (2026-11-04, 625 teams) tops out at 0.10 (6 tasks, 12 teams); 55 teams sit at 0.08. Scaffolding helps E4B: 10.0% to 15.4% (Zenodo). A training-free rank-128 adapter fixes E4B's dropped-letter copying bug, from 15 failures in 18 to 1 (753277). The team's private score is the better of its two finals (752220), so the E4B slot costs the main track almost nothing | Open, and our most reachable prize | 751104, 753277, 753793, 752220 |
| 14 | **A LoRA aimed at efficiency only** (valid tool calls, short thinking), trained on budget-matched data, possibly from open-weight teachers | Staff confirm open-weight teacher trajectories and public HF trajectory datasets are allowed (746046). Every published LoRA has tied or lost, so treat this as a long shot | Unproven | 746046, 751596, 755677 |
| 15 | **Make the second final a different agent** | A near-copy of your best adds about 0.8 expected private tasks; an unrelated agent 2 tasks lower on public adds about 1.0 | Analysis | Dariush Afshar notebook |
| 16 | **An idempotent heredoc editor** that prints `EDIT APPLIED`, `ALREADY APPLIED` or `NOT FOUND`, plus a rule to switch to it when a tool reports a missing argument | A stray backtick at the end of a heredoc command applies the edit, then bash exits 2. A retry then fails the exactly-once check. Tested offline | Ours; unscored | 756051; our parser tests |
| 17 | **A one-line state at the start of each thinking step** (files, edits, last test result, next step) | ADK's summariser keeps every part with `part.text`, and thoughts are text parts, so this should survive compaction. Compaction runs about 9 times per task. Visible text is ruled out by the template bug | Ours; unverified | 753225, 754783, 744844; ADK source |

---

## 3. Things not to try

Each of these has been tried and failed, or carries a known risk that outweighs its gain.

### Settings

| Don't | Why | Threads |
| :--- | :--- | :--- |
| `max_output_tokens: 16384` (the README's suggestion) | Leaves 16k for the prompt; requests past that are rejected and the task is lost. This is the most likely cause of our 0.08. Even 8,192 overflowed once at 24,577 prompt tokens | 747791, 749198, 755289, 745977 |
| `include_thoughts: false` | Since 0.2.13 it no longer turns thinking off; it only drops thoughts from the history. Measured cost: 35 against 51 solved. Use `thinking_budget: 0` if you really want thinking off | 747914, 746250 |
| Thinking off | 23 against 51 solved on 129 tasks, although about 3 times faster | 746250, 752671 |
| `max_output_tokens` equal to `thinking_budget` | The model can spend the whole allowance thinking and emit no action | 755066 |
| `max_tool_calls` below 20 | The harness only warns about remaining calls when the cap is 20 or more (the warning comes at 10 left) | 755944, 749198 |
| 36 to 50+ calls at an 8-minute cap | 36 calls did worse than 28 (14/44 against 17/44). More calls means more exploring before the warning | Pilkwang blog, 748618 |
| Caps of 8 minutes or more with 4,096 thinking, without a runtime projection | The "0.24" bundle, resubmitted byte for byte at 8 minutes, ran out of time and scored nothing; at 7 minutes it finished (0.15). An 8-minute cap projects to about 12 hours for 120 tasks. 40 calls at 8 minutes also ran out. 10-to-15-minute caps timed out | `alexust` notebook, 755677, 748618, 750974, 746541 |
| A 60-second command timeout | Successful checks took up to 104 s; use 120 to 240 s | 755066 |
| `top_p` 0.5 | 3/10, against 6/10 at 1.0 | 755066 |

### Agent structure

| Don't | Why | Threads |
| :--- | :--- | :--- |
| `SequentialAgent` pipelines | Continuation nudges restart the pipeline from its first sub-agent. Stage 2 inherits Stage 1's events and compacts after 1 or 2 calls. Scores of 0.06 to 0.08 | 754636 |
| `ParallelAgent` with tools | Broken in ADK 1.36, and the host won't upgrade. Tool calls run one at a time anyway | 748287 |
| `LoopAgent` | `exit_loop` isn't an allowed tool, so a loop always runs to `max_iterations` | 745792, 747519 |
| Reviewer or analyzer sub-agents | 12B coder plus reviewer: 3/31, against 4/31 for the coder alone. Analyzer: +1 of 129 (noise). They share one clock and one call counter | 750974, 746250, 752511 |
| Graph tools (`search_similar_code`, `get_code_neighbors`, `get_code_subgraph`) | No measured gain (47% against 50%; 50 against 55 of 129). Responses average about 5,800 characters. `get_code_subgraph` takes an array argument, which can hang the server | 746250, 748323, 753973, 746336 |
| Any tool or skill with array arguments (`run_skill_script args`, `get_code_subgraph`) | A malformed array element can freeze vLLM's parser for the rest of the run, so every later task scores 0 and the run can exceed 12 hours. The hang also fires on an array the model writes for a *string* argument (`command:["grep", "x[0]"]`, tested offline), so also keep bracketed lists out of prompt examples | 753973, 746336, 745138 |
| Skills without scripts; "First, call X" setup instructions | The model ignores skills it isn't forced to use, and skipped a setup instruction in 11 of 16 tasks | 750350, 747923 |
| 12B or E4B for the main track | 12B solved 4/31 against 9 to 11/31 for 31B, and writes 3 times as much. A 12B run at an 8-minute cap didn't finish in 12 hours. E4B solved 0/31 | 750974 |

### Prompts

| Don't | Why | Threads |
| :--- | :--- | :--- |
| Copying a top public prompt and expecting its score | The "0.24" prompt scored 0.17 when resubmitted. Most of the 0.22 cluster is the same Budget-Fit family plus noise | Utsav playbook, 748051 |
| Long rule lists | No measured gain; the model drops rules once a run goes wrong. Long prompts cost tokens every call | 745774, 747857, 755289 |
| "Never do X" phrasing | It makes X more likely | 746502 |
| Literal command examples | They raise malformed tool names from 5% to 31% | 745143 |
| Asking for `python3 -c` one-liners with compound statements or backticks | They cause syntax errors | 755289 |
| Relying on a prompt-mandated compile or check step | It gets skipped when the run is in trouble; one run submitted a file that didn't compile | 745774 |
| Asking for visible status or progress text alongside tool calls | The served template moves text that shares a turn with a tool call after the tool result, and closes the turn without opening a new one. Text-only turns end the run and need a nudge. Put state in the thinking instead | 744844 |

### Training

| Don't | Why | Threads |
| :--- | :--- | :--- |
| LoRA as the main bet | No published adapter has beaten its base. It costs 11 to 29% speed, needs a shorter cap, takes about 9 A100-hours per epoch on 200 trajectories, and needs days of setup | 751596, 750713, 755677, 750974 |
| Rank 16 with alpha 32 (scale 2) | The model degenerated: 4 minutes before the first tool call, loops, score 0 | 750713 |
| Training without thoughts, then running with thinking on | Thought blocks grow huge and tasks time out | 750713 |
| Naming the adapter the same as the base model | It resolves to the base model and the adapter is ignored | 750753 |
| Fine-tuning the `-ct` checkpoint directly | Not possible: train on the unquantized QAT twin | 750597 |
| Gold-patch SFT | It doesn't teach tool use: 3/13 against 3/13 | Utsav playbook |
| Teacher trajectories that read outside `/workspace` | The public wheels contain fixed releases of rich, which stronger models copy. A student would learn to look for something that won't exist at scoring | 747248 |
| Closed-model APIs as teachers | Their terms forbid it, and it is unresolved whether competition data may be sent to hosted APIs at all (rule 4) | 742807, 755542, 749585 |
| Full fine-tunes or merged weights | The scorer only accepts LoRA adapters | 743383 |

### Packaging and process

| Don't | Why | Threads |
| :--- | :--- | :--- |
| `.pyc` files in the zip | The scorer throws an exception | 749200 |
| Zips with directory entries | Can fail within an hour; build zips file by file. Ours do | 752282 |
| Judging changes by one leaderboard result | ±2 tasks of noise, and infrastructure failures that look like real scores | 753524, 750521, 751339 |
| Trusting local scores on the public repos | Configs that tied locally scored 0.17 and 0.10 hosted; a change that won 9-0 locally scored lower hosted | 751973, 744319 |
| Timing from fast GPUs or hosted APIs | Kaggle's 4×L4 is about 1.25 times slower per token than a sequential B40, and API-hosted Gemma is much faster still | 747857, 749801 |
| Editing tests, `conftest.py` or `pyproject.toml` | Stripped and reset before grading | README, 744825 |

---

## 4. Harness and scorer facts

### Confirmed by staff

| Fact | Thread |
| :--- | :--- |
| Hidden tasks run one after another; about 120 tasks (about 60 public, 60 private) in one 12-hour run | 743063, 744258 |
| The 12 hours include vLLM start-up; patch validation (about 2 hours) is excluded; going over errors the whole submission | 745805, 743663, 743063 |
| `eval_config.yaml`: only its four fields are read, and only during the agent phase; the grader's pytest timeout is fixed at 300 s | 743063, 748428 |
| The hidden repos are private and none of the training repos appear; reference patches validate at 100% | 744951, 747248, 744259 |
| Hidden tasks were filtered with a strong commercial model: kept if it solved them or missed by one assertion; impossible tasks were removed | 748428, 743817 |
| The package under test is importable in place in both sandboxes; the agent can run pytest | 748428 |
| Scoring uses the same sandbox image as the public harness, with different wheels | 742882, 748428 |
| No private task touches an `async def` function | 745998 |
| LoRA only; adapters up to rank 64 have scored; the scorer sets `VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS=1`. "Up to 64" is an observation about 31B, not a limit: the launcher accepts ranks 1, 8, 16, 32, 64, 128, 256, 320 and 512 (`adk_submission` 0.2.13 source) | 743383, 749191 |
| Small-model bonus ($10,000): the best private score among E2B and E4B submissions; the entry must be one of the team's two finals; the main track's tie-breaking applies | 751104 (host) |
| Trajectories from other open-weight models, and public HF trajectory datasets, are allowed for training | 746046 |
| External models are allowed within their licence terms | 742807 |
| One base model per submission; adapters may differ per agent | 745805, 748287 |
| The private score is the better of the two selected finals | 752220 |
| One submission per day, one pending at a time; queues have run 14 to 33 hours | 747519 |
| No per-task diagnostics and no replays will be published | 745805, 749953 |

### Measured by the community

| Fact | Thread |
| :--- | :--- |
| Compaction runs at 14,336 tokens, with interval 5, overlap 2 and retention 5. The summary call ignores your sampling settings. It ran about 9 times per task locally (4,248 summaries in 463 evaluations) | 753225, 747186 |
| The summariser keeps every event part with `part.text` and doesn't exclude thoughts; LiteLLM stores reasoning as `Part(text=..., thought=True)`. So with `include_thoughts: true`, thinking should reach the summary. Not yet confirmed in an `adk-submission` session dump | google-adk 1.36.1 source |
| A text-only model turn counts as a final answer: the harness nudges the agent to continue, and 4 consecutive turns without a valid tool call end the task. A call the parser can't read becomes such a text turn | HARNESS_README §5 |
| The public leaderboard has exactly 58 tasks | 743506 |
| Scorer versions: `swegemma` 0.2.11, `adk-submission` 0.2.13, `google-adk` 1.36.1, vLLM 0.19.1. Builds have changed without a version bump, so compare by checksum | 750753, 748323 |
| The served chat template is the original June version, not the July fix, and it mishandles assistant turns with text plus tool calls | 744844 |
| `submit_patch` and `get_status` don't use up tool calls; rejected (malformed) calls don't count either, but they cost time | README, 747168 |
| vLLM drops a tool call written inside an unclosed thought (~1% of runs) | 753521 |

---

## 5. Known bugs and workarounds

| Bug | Workaround |
| :--- | :--- |
| Array arguments can hang vLLM's tool parser for the rest of the run (753973, 746336) | Declare no array-argument tools. If you use skills, keep `args` flat and never put code in them |
| `edit_file` loses `old_string` when Gemma closes the previous string with a backtick instead of `<|"|>`. The parser runs on to the next delimiter and swallows the next argument (756051, 747168; reproduced offline) | Use a heredoc editor through `run_command`; switch to it after any "missing argument" error; re-read before retrying; never resend an identical failed call |
| A heredoc command that ends with a stray backtick applies the edit, then bash exits 2 with a syntax error. An identical retry then fails the exactly-once check (tested offline) | Make the editor idempotent and have it print `EDIT APPLIED` / `ALREADY APPLIED` |
| Visible text in the same turn as a tool call is mis-rendered by the served template: it moves after the tool result, and the turn closes without opening a new one (744844) | Don't prompt for narration next to tool calls; keep state in the thinking |
| Context overflow ends the task with an empty patch (744692) | Keep history small; `max_output_tokens` at 8,192 or lower |
| Compaction drops tool history (754783) | Stay under 14,336 tokens: small reads, few turns |
| Plain JSON quotes in a string argument are kept, and the value is cut at its first comma: `command:"python3 -c 'f(a, b)'"` arrives as `"python3 -c 'f(a` (746336; tested offline) | Never show argument values in JSON-quoted form in the prompt |
| Public wheels shadow the workspace (requests, httpx) and ship a fixed rich release (747248) | Local evaluation only; check `pkg.__file__`. Not an issue on the hidden set |
| The local subprocess sandbox rewrites `/tmp` and `/workspace` inside command text, including heredocs (750753) | Local only; the scorer uses Docker |

---

## 6. Timing numbers for budget planning

| Quantity | Value | Thread |
| :--- | :--- | :--- |
| 31B decode speed on 4×L4 | 33 to 35 tokens/s (12B: 62 to 64) | 750974 |
| Model-call latency | 1.4 s + 28.7 ms per output token | 750974 |
| Median output per call | 127 tokens; about 8,100 output tokens per task | 750974 |
| Median seconds per model call | 10.3 s | 750974 |
| Median seconds per tool call | 12.2 s | 750974 |
| Kaggle throughput | 900.8 s per million model tokens; 8.68 s per call with thinking | 746250 |
| Mean task time at 7 min / 28 calls | 296 s; 25% hit the cap; 78% end with a patch | 750974 |
| Mean task time at 8 min / 28 calls | 5.4 min (A100); about 324 s on L4 | 750974, Utsav |
| Overhead per task beyond the cap | About 0.5 min (setup and verification) | 746250 |
| vLLM start-up on L4 | 454 to 743 s normally; once above the 1,200 s limit | 747519 |
| Grading cost per task | About 5 s setup plus 1 to 40 s of pytest | 748443 |
| Thinking time cost | Default thinking 3.85× slower than none; HIGH 4.87× | 748168 |
| LoRA slowdown | 11 to 29% per task | 749191, 755677, 751596 |
| A successful 31B pass | 40 to 50 model and tool calls, 300 to 350k tokens | 746250 |

---

## 7. Resources

| Resource | What it is | Thread |
| :--- | :--- | :--- |
| `zbigniewkirchner/gemma-4-agent-do-gold-patches-pass-locally` plus the two datasets | Scorer-like local sandbox; reference patches pass on 127 of 129 | 751487 |
| `zbigniewkirchner/gemma-4-agent-run-your-agent-locally` | A/B two bundles on 12 tasks in 1.5 to 2 hours | 752671 |
| `rodrigospalma/ood45-bugfix-split` | 45 held-out post-release tasks in the swegemma format | 750573 |
| `moshegolderson/freshswe-py` | 663 validated tasks from 33 repos | 751707 |
| `adesolanke/gemma4-swe-agent-trajectories` and github `damsolanke/gemma4-swe-kit` | 3,586 SWE-rebench trajectories converted to the harness format; vLLM-like proxy, replay tool, LoRA canary | 745143 |
| `dmitriigluzdov/gemma-4-serving-and-lora-verification-kit` | 103 resolved 31B runs with reasoning, about 1,600 external runs, task-soundness audit | 750974 |
| `magicsword001/robust-edit` | Single-string editor skill | 747923 |
| `kimdonggyu1255/gemma-4-agent-instruments-kit` | Build fingerprints, graph-call replay, trace helpers | 748323 |
| `michi883/ple-proj-svd-r128` | Training-free E4B copy-bug adapter | 753277 |
| `ryanholbrook/gemma-4-developer-agent-small-model-leaderboard` | Daily small-model standings | 751104 |
| Public entries with full histories | `rodriguescarson/gemma-swe-agent`, `emamira02/gemma4-swe-agent`, `happyc0der/gemma-swe-agent`, `lmassaron/gemma-4-developer-agent` (github) | 751973, 755172 |

---

## Public notebooks

### The public recipe has converged

Across the parsed notebooks that declare budgets:

- Most use **8 min / 28 calls / thinking 4,096 / output 8,192 / temperature 0.2**, a single agent, and a prompt that bans the graph tools while still declaring them.
- Almost all descend from three notebooks: `verracodeguacas` Budget-Fit, `matterhorn3838` SuperAgent and `flexonafft` Budget-Aware v2.
- The "0.24" and "0.22" notebooks are this recipe plus prompt edits.

### Repeat-draw evidence (the most useful thing in the notebooks)

| Package | Draws (solved of 58) | Source notebook |
| :--- | :--- | :--- |
| Budget-Fit files | 8 to 11 over 10 draws, mean 10.0 | `dariushafshar/gemma-4-most-run-public-config-averages-10-58`, `dmitriigluzdov/gemma-4-public-agent-ideas-and-evidence` |
| Budget-Aware v2 files | 7, 7, 9, 11, 13 | `dmitriigluzdov/gemma-4-public-agent-ideas-and-evidence` |
| "LB 0.24" files | 14 (author), 7 and 9 (resubmitted), 10 (0.17), and one run past the limit | `dariushafshar/...bronze-is-a-124-team-tie`, `alexust/one-bundle-three-outcomes-0-24-0-17-no-score` |
| T8 static | 0.20, then 0.15 for identical files | `navyadevadiga/gemma4-swe-agent-t8-static` |
| One budget-aware archive | 0.12, 0.10, 0.06 | `dmitriigluzdov/gemma-4-measure-before-you-tune` (via `zhukovoleksiy`) |
| A Budget-Aware v10 archive | 0.13, then 0.17 (queue times 22 to 61 h) | `victorzhong0110/same-bytes-two-scores` |

Across all 432 notebooks that declare settings, the most common are: 8 min (74 notebooks), 28 calls (88), thinking 4,096 (140), output 8,192 (131), temperature 0.2 (148). 30 notebooks still use output 16,384. 12 train a LoRA, and none of them reports a score above the base recipe.

### Single-run results worth knowing

| Notebook | Result |
| :--- | :--- |
| `dmitriigluzdov/gemma-4-task-soundness-serving-and-evaluation` | 114 of 129 public tasks are sound. A single agent with 4 tools solved 27/70, against 16/70 for a two-agent reference. On rich, both solved 12/44, but the single agent took 43% less time. A short LoRA lowered the loss but solved fewer |
| `leoprovorov/single-agent-anytime-patch` (from Gluzdov's 692 runs) | Thinking-on config: 49% of runs that produced a patch resolved. Runs with 14 or fewer calls: 52% resolved; 15 to 20 calls: 5%. 64 of 114 tasks were never solved by any config |
| `dmitriigluzdov/gemma-4-public-agent-ideas-and-evidence` | 187 notebooks catalogued, 74 mechanisms. Paired 31 tasks: Budget-Fit 9, Budget-Aware 9, with edit-fallback and file-shortlist tools 8 |
| `alexust/one-bundle-three-outcomes...` | 8-min cap ≈ 12 h on the scorer; 7 min ≈ 40 min of margin for at most −1 task in 30; 6 min ≈ 1.5 h of margin for −3 to −5 in 30 |
| `evgendvorkin/can-gemma-4-become-a-software-engineer` | Budget-aware reproductions: 0.13, 0.13, 0.17. "Context safety" prompt: 0.18. Thinking 1,024: 0.15 (single draws) |
| `boristown/03-kaggle-agent-optimization` | Claims 0.24 with 7 min, `max_output_tokens` 6,144, batched `git grep -n`, a twin-implementation check, and `pytest -x -q \| tail -40` |
| `boristown/gemma-4-e2b-lora-fine-tuning-swe-agent-baseline` | E4B and E2B LoRA journey: 0.01 to 0.06 public. Truncating context in training data taught blind edits |
| `averywright/gemma-4-caveman-thinking-0-20` | Budget-Fit plus "think like a caveman" (terse thinking): 0.20, one draw |
| `lambdaderta/single-agent-tuning` | 6 min, 48 calls, temperature 1.0, `top_k` 64: 0.20, one draw |
| `zhukovoleksiy/gemma-4-walkthrough-findings-submission` | Running log of forum findings. Reports that wheelhouses 29 to 31 keep the patch on errors and let graph lookups accept short names |
| `hitarthjain0/gemma-4-agent-what-took-lb-0-12-0-24` | The 0.12 → 0.24 path came from doing less: one agent, no graph tools, a hard call cap and an early-edit rule |
| `ryanholbrook/gemma-4-developer-agent-small-model-leaderboard` | Small-model board, 2026-11-04: top 0.10 (12 teams) out of 625 |

---

## 8. Open questions

- Does the 0.2.11 harness now save the working-tree diff when the model call fails with a context error? Nothing confirms it; assume not.
- What gave the leader 3 extra tasks on 29 Oct? Their only public comment is that LoRA "can score above 0".
- May competition data be sent to hosted model APIs (rule 4)? Unanswered (755542); use self-hosted models.
- Does a tie go to the earlier submission? This matters for the small-model bonus, where 12 teams are tied at the top of the public board. Check the rules page.
