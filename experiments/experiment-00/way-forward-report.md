# The Way Forward: Research Report and Experiment 01 Plan

**Written:** 2026-11-05. 27 days until the final submission deadline (2026-12-02, 11:59 PM UTC).
**Revised:** 2026-11-05, after reading all 306 forum threads (including every staff comment) and the public notebooks through the Kaggle CLI. Revised again the same day after a review that read the harness, ADK and vLLM source; see [section 11](#11-follow-ups-from-the-2026-11-05-review).
**Inputs:** [post-mortem.md](post-mortem.md), [ideas-to-0.40.md](ideas-to-0.40.md), [docs/promising-ideas-and-things-not-to-try.md](../../docs/promising-ideas-and-things-not-to-try.md), and the sources at the end.

---

## 1. Recommendation

1. **Experiment 01 fixes our mechanical losses.** Use the Budget-Fit budget shape:
   - 28 calls, 80 turns, 240 s command timeout
   - `max_output_tokens` 8,192; thinking 4,096 with `include_thoughts: true`
   - a 7-minute cap instead of 8, for runtime safety

   Add three prompt changes the forum measured: multi-line edits through a heredoc instead of `edit_file`, commands described in prose rather than as literal examples, and test output piped through `tail`. Add three more from our own review (section 11):
   - make the heredoc editor idempotent: it prints `EDIT APPLIED` or `ALREADY APPLIED`;
   - switch to the heredoc when a tool reports a missing argument;
   - check the working-tree status and diff when unsure what has been done.

   Submit on day one. Expect an average of about 10 of 58 (0.17). Any single draw will land between about 0.13 and 0.22.
2. **Measure with paired local runs, not the leaderboard.** Identical files score anywhere from 8 to 11 of 58 across submissions (Budget-Fit, 10 draws). Run experiment 00 and then 01 on the local dev set while the submission is queued.
3. **Skip LoRA for the main track unless spare GPUs appear.** Every published adapter has tied or lost against its base, including rejection-sampling on Gemma's own runs, and adapters slow each call by 11 to 29%. See section 5.
4. **Keep one flat agent.** A single agent solved 27 of 70 against 16 for a two-agent design (Gluzdov). `SequentialAgent`, `ParallelAgent` and `LoopAgent` each have harness bugs that make them worse.
5. **Use the second final slot on E4B for the $10,000 small-model bonus.**
   - The small-model public board tops out at 0.10 (12 teams; 625 teams in all).
   - Our private score is the better of our two finals, so this costs the main track almost nothing.
   - Main-track prizes need a top-3 private score, which no published method reaches. The bonus is our most reachable prize.
   - The bonus entry must be one of our two finals (751104). Ties probably go to the earlier submission, so we must beat every other E4B team outright and submit our E4B candidate early. Decide on 28 Nov: if our E4B isn't clearly above 6 of 58, the second slot goes to a different 31B agent.
6. **Realistic goal:** an average of 11 to 13 public tasks (0.19 to 0.22), with a chance of a 0.24 draw. The 0.40 target isn't supported by any evidence; see [ideas-to-0.40.md](ideas-to-0.40.md).

---

## 2. Where we stand

### Leaderboard

Team bests, from the 2026-11-01 snapshot (4,298 teams) and the live board on 2026-11-05.

| Score | Teams | Notes |
| :--- | ---: | :--- |
| 0.29 | 1 | Yurnero; best of 18 submissions; held 0.24 from 2 Oct to 29 Oct |
| 0.24 | 9 | 14 of 58 |
| 0.22 | about 60 | 13 of 58 |
| 0.15 | 614 | The median team's best |
| 0.08 | 232 | Us; ranks about 3,343 to 3,574 |

**Team bests overstate true averages.** For example, the Budget-Fit files average 10.0 of 58 over 10 draws, and the "0.24" files drew 7 and 9 when resubmitted. A team that submitted 20 times and shows 0.22 has an average of about 0.17.

**Small-model board (E2B and E4B only, 2026-11-04):** 625 teams.

| Score | Teams |
| :--- | ---: |
| 0.10 | 12 |
| 0.08 | 55 |
| 0.06 | 145 |
| 0.05 | 186 |

### Submission capacity

| Item | Value | Source |
| :--- | :--- | :--- |
| Time from submission to score | Median about 20 h; recently 18 to 30 h | Leaderboard tracker; threads 755318, 755527 |
| Pending submissions per team | 1 | 747519 (staff) |
| Scored submissions left before 2 Dec | About 20 to 25 | Our estimate |
| Running past 12 hours | The whole submission errors; vLLM start-up counts; patch validation does not | 743063, 745805, 743663 (staff) |
| Final selection | 2 submissions; the private score is the better of the two | 752220 (staff) |
| Small-model bonus | $10,000 for the best E2B or E4B private score; the entry must be one of the two finals; same tie-breaking as the main track | 751104 (host) |

### Dates

| Date | Event |
| :--- | :--- |
| 12 Nov | Paper track deadline (optional) |
| 25 Nov | Entry and team-merger deadline |
| 2 Dec | Final submission |

---

## 3. What the community has learned

The full digest, with thread numbers, is in [docs/promising-ideas-and-things-not-to-try.md](../../docs/promising-ideas-and-things-not-to-try.md). The findings that shape this plan:

| Finding | Evidence | Threads |
| :--- | :--- | :--- |
| The harness, not the model, sets the ceiling | DeepSeek V4 Pro and Qwen3.6-27B through the same harness: +4 to +5 of 124. 48 of 123 tasks solved by no model | 747168 |
| Localization is solved; the fix and the commitment are not | 18 of 41 failures were wrong fixes in the right place; 11 opened the right file and never edited; the right file appears by call 2 | 751596, 752848 |
| Early commitment matters | Runs with 14 or fewer calls: 52% resolved; 15 to 20 calls: 5%. First edit by call 12: 66% solved | Gluzdov notebook, 749198 |
| Configuration matters more than wording | Thinking off: 23/129 against 51. `include_thoughts: false`: 35. 25 calls instead of 50: −14. An empty system prompt: 43 against 44 | 746250, 747857 |
| Context overflow and compaction destroy work | Overflow ended the task (empty patch in 0.2.7). Compaction summaries drop all tool calls and results | 744692, 745977, 754783 |
| `edit_file` breaks on backticks and docstrings | 43% of calls failed in one study; up to 51 identical retries | 747923, 756051, 748323 |
| Literal command examples cause malformed calls | 31% against 5% malformed tool names | 745143 |
| Array tool arguments can hang the server | Every later task scores 0, and the run can exceed 12 hours | 753973, 746336 |
| The leaderboard is noisy and sometimes broken | Identical files: 8 to 11 of 58. One 0.18 package came back 0.01. A failure wave on 13 to 28 Oct was scorer-side | Dariush Afshar notebook, 750521, 751339 |
| Hidden tasks were filtered with a strong commercial model and reviewed for solvability | Kept if solved, or missed by one assertion | 748428, 743817 (staff) |
| Open-weight teachers and public trajectory datasets are allowed for training | — | 746046 (staff) |

Settings that silently changed between builds:
- `include_thoughts: false` no longer turns thinking off (747914).
- Graph tools went from returning almost nothing to answering 270 of 314 queries (748323).
- Error handling became more forgiving: unknown tools return errors, and edits to tests are stripped.

Compare builds by checksum, not version number.

---

## 4. Agentic frameworks: what fits here

### Our constraints

- YAML only; the 9 harness tools plus `agent_tool` sub-agents
- One clock, one call counter and one turn counter for all agents
- Tool calls run one at a time
- A 32k context, with compaction at 14,336 tokens that drops tool history
- About 6 minutes per task, including setup

| Framework or idea | Fits here? | What this competition measured | Verdict |
| :--- | :--- | :--- | :--- |
| **SWE-agent's ACI lessons** (windowed views, concise output, edits that check syntax) | Partly, through prompt habits and a heredoc editor | The robust-edit skill cut edit failures from 43% to 11% (747923) | **Adopt** |
| **mini-SWE-agent** (bash only, linear history) | Yes; it is our shape | Single-agent bundles dominate the public top | **Our shape** |
| **Agentless** (localize, repair, validate) | As a call plan inside one agent | The edit deadline is the effective part (749198) | **Adopt as pacing** |
| **Multi-agent pipelines** (`SequentialAgent`, scout, reviewer) | Allowed but buggy | 0.06 to 0.08 for sequential pipelines (754636); 3/31 against 4/31 with a reviewer (750974); 16 against 27 of 70 (Gluzdov) | **Avoid** |
| **`ParallelAgent` and `LoopAgent`** | Broken: no parallel tool calls, no `exit_loop` | — | **Avoid** |
| **Graph-based retrieval** (AutoCodeRover-style) | Tools exist | No gain (50 against 55 of 129); large outputs; array-argument hang risk | **Avoid** |
| **Multi-rollout selection** (SWE-Replay, SWE-HERO) | No; one clock, and the agent can't see the tests | — | **Avoid** |
| **Kimi-Dev, SWE-Gym, SWE-smith, R2E-Gym** (training recipes and data) | As LoRA data only | Teacher data has tied or lost so far (751596) | **Only with spare compute** |

Pattern: discipline beats machinery for budget-starved models, and here even discipline written in the prompt binds weakly once a run goes wrong (745774). The levers that work are structural: budgets, the edit deadline, the editing route, and context size.

---

## 5. LoRA adapters: is it time?

### Verdict

**Not for the main track, unless an A100 or H100 becomes available. Decide by 15 Nov.**

| Argument | Evidence |
| :--- | :--- |
| No published adapter has won | Teacher SFT (Qwen3-Coder-480B, DeepSeek V4 Flash): 31 to 37 of 98 against 38 for the base prompt. Rejection-sampling on own runs: tied or lost. Gold-patch SFT: 3/13 against 3/13. E4B SFT: no gain. 1,500-trajectory LoRA: a wash (751596, 753793, 750961, 750713) |
| Little to distil | Stronger teachers solved only +4 to +5 of 124 in this harness (747168) |
| Adapters cost speed | 11 to 29% slower per task; at 8 min / 4,096 thinking, one adapter run exceeded 12 hours; at 6 min / 2,048 it scored 0.17, equal to its base (749191, 755677) |
| Cost | About 9 A100-hours per epoch on about 200 trajectories for 31B (750974); trajectory generation costs more |
| Still untested | On-policy RFT plus DPO over 4 to 8 samples per task with efficiency filtering (751596's plan); RL; an efficiency-only adapter that teaches valid calls and short thinking |

### If we do try one

The recipe and the pitfalls, all from the threads:

- **Base:** the unquantized QAT twin (750597).
- **Shape:** all 7 projections; rank 16 to 32 with alpha equal to rank or half of it. Alpha 32 at rank 16 degenerated (750713).
- **Data:** match thinking between training and inference (750713). Drop teacher trajectories that read outside `/workspace` (747248). Open-weight teachers and public HF trajectory sets are allowed (746046).
- **Serving:** never name the adapter like the model (750753). Rank 64 or below has scored. Prove activation with a logprob change (749528) or the gemma4-swe-kit canary (745143).
- **Budget:** re-project runtime with a 30% slowdown; 6 min with 2,048 thinking is known to fit.

### The exception: E4B

A training-free rank-128 adapter built from E4B's own `per_layer_model_proj` tensor fixes its copying bug: 15 of 18 copy tests failed without it, 1 with it (753277; dataset `michi883/ple-proj-svd-r128`). This needs no training, only a check that it loads and helps on our dev set. It belongs to the E4B track below.

Rank 128 is not a format risk. The scorer's launcher (`adk_submission` 0.2.13, `server.py`) rounds an adapter's rank up to vLLM's buckets (1, 8, 16, 32, 64, 128, 256, 320 or 512) and defaults to 128. The validator has no rank limit. "Up to rank 64" was a staff observation about 31B submissions, not a limit. The copy test ran on the competition's vLLM wheel with tensor parallelism 4 and `--max-lora-rank 128`. The open question is the benefit under agent conditions; see section 11, item 4.

---

## 6. Experiment 01: "Budget-Fit Baseline"

### Hypothesis

Experiment 00 lost most tasks to context overflow (`max_output_tokens` 16,384), a 5-minute cap and an unpaced prompt. With the Budget-Fit budgets, a paced prompt, heredoc edits and prose instructions, the average rises to about 10 of 58 (0.17), with any draw between 0.13 and 0.22. The run projects to at most 11.0 hours (the green band of the timing gate in milestone 5).

### Changes from experiment 00

| File | Experiment 00 | Experiment 01 |
| :--- | :--- | :--- |
| `configs/sampling.yaml` | `max_output_tokens: 16384`, thinking 4,096, temperature 0.2, top_p 0.95 | `max_output_tokens: 8192`; the rest unchanged |
| `eval_config.yaml` | 60 s / 40 calls / 5 min / 60 turns | `timeout_seconds: 240`, `max_tool_calls: 28`, `max_time_minutes: 7`, `max_turns: 80` |
| `agent.yaml` | 6 tools | Unchanged. No graph tools, which also avoids the array-argument hang |
| `prompts/system.md` | 6-step workflow | Paced plan, heredoc editing, prose instructions (draft below) |

**Why 7 minutes.** Direct evidence from the `alexust/one-bundle-three-outcomes-0-24-0-17-no-score` notebook:
- The "LB 0.24" bundle, resubmitted byte for byte at 8 minutes, ran past the limit and scored nothing.
- The same bundle at 7 minutes finished and scored 0.15.
- Their timing of 101 local runs puts an 8-minute cap at about 12 hours for 120 tasks on the scorer. 7 minutes buys about 40 minutes of margin and costs at most 1 solved task in 30.
- 40 calls at 8 minutes also ran past the limit.

Other teams report the same (755677, 756044, 748618). Don't go back to 8 minutes unless local L4 timing projects under 10 hours.

**The 7-minute margin is thin.** The same notebook projects 7 minutes at about 11.3 hours, and our own estimate from the timing table is about 11.0. A gate of "under 10.5 h" would push us to 6 minutes, which costs 3 to 5 tasks in 30. So the gate in milestone 5 uses bands instead. The 28-call cap is what keeps the mean task time down: an agent without a working call cap took about 10 hours even at a 4.5-minute cap (746250). The cheapest margin comes from fewer and faster calls. The call-saving prompt in that notebook projected 0.9 h shorter at every cap.

**Why 28 calls.** Fewer than 20 disables the harness's budget warning; 36 did worse than 28; 25 cost 14 tasks at a long cap.

### Draft `prompts/system.md`

Commands are described in prose on purpose: literal examples raise malformed tool calls (745143).

```markdown
You fix one issue in the Python repository at /workspace. Tests written by the project's
maintainers, which you cannot see, will check your fix. You have 28 tool calls and 7 minutes.
get_status and submit_patch are free; check get_status around call 10 and call 20.

Plan:
- Calls 1-8, locate. In one run_command, search the source for several distinctive names
  and phrases from the issue at once, with line numbers and a few lines of context. Then
  read only the relevant line range with read_file, always giving both start_line and
  end_line, at most 80 lines. Also look at the existing tests for that module to learn
  the expected names, messages and conventions.
- By call 12 you must have edited source code. If unsure, make your best minimal fix now
  and refine it afterwards.
- Calls 13-20, verify. Run that module's existing test file with pytest in quiet,
  stop-on-first-failure mode, piping the output through tail so you see the end.
  Make at most one repair.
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
- Keep scratch files in /tmp. The environment is offline; packages are installed.

Finish: look at the working-tree status and diff, remove anything stray in /workspace,
then call submit_patch and confirm files_changed is above zero.

Think briefly, a few sentences per step, then act.
```

### Milestones

| # | Milestone | Done when |
| :--- | :--- | :--- |
| 1 | Submit | Validated and submitted on 2026-11-05 or 06 |
| 2 | Experiment 00 evidence | Experiment 00 has run on the 12-task dev set locally; failures labelled; H1 to H5 confirmed or rejected |
| 3 | Larger dev set | 30 tasks from the 114 sound public tasks (Gluzdov's list), plus OOD-45 as an untouched check set |
| 4 | Experiment 01 local | Resolution rate, failure labels, first-edit call, malformed-call rate, `edit_file` failure rate, compaction count and the compaction summary texts. Call failures sorted by the classifier in section 11, item 3 |
| 5 | Timing | Mean, median and p95 on Kaggle L4×4, one task at a time. Project 120 tasks as start-up + Σ min(task time, cap) + 0.5 min per task. **Green ≤ 11.0 h:** submit. **Amber 11.0 to 11.5 h:** submit only if no slower per task than Budget-Fit; look for time savings first. **Red > 11.5 h:** don't submit; fix the cause before touching the cap. Re-project after any change that makes calls slower (more thinking, an adapter, a longer prompt, more test runs) |
| 6 | Leaderboard | One public score; a resubmission later to estimate our own spread |

### Experiment 02 options, chosen by the failure labels

| Largest failure | Experiment 02 |
| :--- | :--- |
| `budget-exhausted` or never edited | Thinking 2,048 against 4,096; batched candidate listing; edit deadline at call 10 |
| `incomplete-fix` or `regression` | Contract-copy and twin-fix instructions; read neighbouring tests |
| Malformed or repeated calls | Make the heredoc editor the only multi-line route; shorter prompt; A/B the editor described in prose against one literal heredoc template |
| Compaction or overflow | Smaller reads, `head` limits, fewer turns; a one-line state at the start of each thinking step (section 11, item 2) |
| `wrong-location` | Candidate listing before reading (747980) |

---

## 7. How we will measure

- **Dev set:** 30 sound public tasks in the scorer-like sandbox from `run-baseline.ipynb`, plus OOD-45 (`rodrigospalma/ood45-bugfix-split`) as an untouched set from other repos. Report results per repo.
- **Free compute first.** Gemma on Kaggle TPU v5e-8 with vllm-tpu matched GPU results (750907). Zbigniew's A/B notebook compares two bundles on 12 tasks in 1.5 to 2 hours (752671).
- **Paired comparisons only.** Promote a change only if all of these hold:
  - at least 75% of the discordant tasks favour it, with at least 8 discordant tasks
  - no rise in p95 time
  - no fall in patch rate
  - a mechanism you can see in the traces
- **Timing:** only Kaggle L4x4 timing counts. Other GPUs run about 1.25× faster or more (747857). Apply the timing gate in milestone 5.
- **Leaderboard:** count solved tasks, not decimals. Resubmit the best config at least once before the finals.
- **Record:** one row per run in `experiments/results.csv`.

---

## 8. Calendar

| Dates | Main track (31B) | E4B track (bonus) |
| :--- | :--- | :--- |
| 5 to 6 Nov | Submit experiment 01. Run experiment 00 locally. Fix the 16,384 advice in the quick reference | — |
| 7 to 10 Nov | Build the dev set and the call-failure classifier; run experiment 01 locally; experiment 02 by failure labels. Submit daily | Port the experiment 01 bundle to E4B. Rerun the adapter copy test with thinking on, temperature 0.2, the 273-word list and a regression count; if the fix is partial, try rank 256 and 512 |
| 11 to 15 Nov | Experiments 03 and 04 (context, fix quality). **15 Nov: LoRA go/no-go**, by GPU availability | Paired E4B run with and without the adapter (measure edit-match failures). Submit E4B with and without it |
| 16 to 25 Nov | Iterate on what the paired runs promote. Resubmit the best config once | Tune E4B (budgets, prompt). E4B is fast, so it can use more calls. **Submit the E4B final candidate early**: ties probably go to the earlier submission |
| 26 to 30 Nov | Freeze candidates; only changes that pass the gate | Freeze. **28 Nov:** keep E4B as the second final only if it is clearly above 6 of 58; otherwise use a different 31B agent |
| 1 to 2 Dec | Finals: best 31B plus best E4B. Both must be past runtime checks | — |

---

## 9. Risks

| Risk | Effect | Mitigation |
| :--- | :--- | :--- |
| Running past 12 hours | Score 0 | The timing gate in milestone 5; never raise time and calls together; re-project after anything that slows calls |
| Array-argument parser hang | Every later task scores 0 | No graph tools; no skills with array arguments; no bracketed lists as argument values in the prompt. The hang can also come from an array the model writes for a string argument, which we can't prevent |
| A tie on the small-model board | The bonus goes to an earlier submission | Beat the field outright; submit E4B candidates early; among equal candidates, select the earlier one |
| Context overflow or compaction | A lost or confused task | Small reads; 8,192 output cap; few turns |
| Infrastructure failures (blank, 0.00, timeouts) | A lost day | Resubmit unchanged; don't change the agent because of one bad draw |
| Local results don't transfer | Wrong promotions | Paired runs, OOD-45, resubmit before deciding |
| Overfitting to the public 58 | Private score drops | Second final is a different agent (E4B) |
| Docs go stale | Wrong assumptions | Re-read the forum weekly with the Kaggle CLI |

---

## 10. Open questions

1. ~~Are outputs from other models allowed for training?~~ Yes: open-weight teachers and public HF trajectory datasets (746046), and external models within their licence terms (742807).
2. ~~Does compaction run inside a task?~~ Yes, at 14,336 tokens, and it drops tool history (753225, 754783).
3. ~~Are tasks run one at a time?~~ Yes (743063, staff).
4. Does the current harness save the working-tree diff when a model call fails with a context error? Fixed according to one notebook (zhukovoleksiy); not confirmed by staff. Assume it doesn't.
5. What did the leader change on 29 Oct? Unknown. Their only hint: "It is possible to score > 0 with a LoRA adapter" (755677), and asking about time spent locating against editing (751596).
6. May competition data be sent to hosted APIs (rule 4)? Unanswered (755542).
7. Does a tie go to the earlier submission? This matters for the small-model bonus. Check the rules page.
8. Does `adk-submission` keep thought parts in the session events, so that compaction summaries see them? The ADK code path says yes; confirm with a local session dump.

**Kaggle access, working as of 2026-11-05 (CLI 2.2.5):**

| Task | How |
| :--- | :--- |
| Leaderboard | `kaggle competitions leaderboard gemma-4-developer-agent -s` |
| Discussions | `kaggle competitions topics list gemma-4-developer-agent -s new`, then the Python API `KaggleApi().forums_topic_show(id)` for the post body plus all comments in one call |
| Notebooks | `kaggle kernels list --competition gemma-4-developer-agent --sort-by voteCount`, then `kaggle kernels pull <ref>` |
| Rate limit | Keep requests sequential, about 2 to 3 seconds apart; parallel bursts get 429s for many minutes |

---

## 11. Follow-ups from the 2026-11-05 review

Five issues came up in a section-by-section review of these documents. Each was checked against the forum download, the source of google-adk 1.36.1, vLLM 0.19.1's `gemma4_tool_parser.py` and `adk_submission` 0.2.13, and small offline tests. The working principle: the public recipe is the baseline, not the ceiling. We try untested ideas, and adopt only what passes the gate in section 7.

### Item 1: The 7-minute runtime margin

- **Evidence:**
  - 8 minutes: Budget-Fit V5 scored 10 times. The "LB 0.24" bundle at 8 minutes once ran out of time; at 7 minutes it finished (0.15).
  - The `alexust` notebook projects 7 minutes at about 11.3 h for 120 tasks, with 40 to 45 minutes of margin. It projects 6 minutes at about 10.5 h, at a cost of 3 to 5 tasks in 30. Its call-saving prompt was about 0.9 h shorter at every cap.
  - An agent without a working call cap took about 10 h even at 4.5 minutes (746250).
- **Decision:**
  - Keep 7 min / 28 calls.
  - Replace the "under 10.5 h" gate with the green, amber and red bands in milestone 5.
  - Buy margin with fewer and faster calls before cutting the cap.

### Item 2: Keeping progress through compaction

- **Evidence:**
  - Visible text in the same model turn as a tool call triggers a chat-template bug. The template moves the text after the tool result and closes the turn without opening a new one (744844).
  - A text-only turn counts as a final answer, so the harness has to nudge the agent to continue.
  - ADK's summariser keeps every part that has `part.text` and doesn't exclude thoughts (`llm_event_summarizer.py`). LiteLLM stores Gemma's reasoning as `Part(text=..., thought=True)`. So with `include_thoughts: true`, the thinking text should reach the summary, while tool calls and results don't.
  - Compaction is frequent: 4,248 summary calls in 463 local evaluations, about 9 per task (753225).
  - Submissions can't change the summary prompt (747186, 744844).
- **Decision:**
  - Experiment 01 gets the "check status and diff when unsure" rule.
  - Experiment 02 candidate: a one-line state (files, edits, last test result, next step) at the start of each thinking step.
  - Before running it, confirm locally that summaries contain the thinking, and log every summary text.
  - Never ask for visible status text next to tool calls.

### Item 3: The vLLM tool parser

- **Mechanism, reproduced offline:**
  - A string argument ends at the next `<|"|>` token. When Gemma closes a string with a backtick instead, the parser runs on into the next argument's opening delimiter. The next argument's name is swallowed, and its value becomes a key: `{"new_string": "y = 2`,old_string:", "class C(TypedDict, total=False)": "`<|\"|>"}`. That is the 51-call signature in 756051.
  - Only arguments after the badly closed one are lost, so a one-argument tool such as `run_command` can't lose an argument.
- **Other findings:**
  - Plain JSON quotes are kept, and a quoted value is cut at its first comma.
  - The array hang (753973) also fires when the model writes an array for a string argument: `command:["grep", "x[0]"]` never returns.
  - A heredoc edit that ends with a stray backtick applies the edit, and then bash reports a syntax error (exit 2). An identical retry then fails the exactly-once check.
- **Decision:**
  - Experiment 01 gets the idempotent heredoc editor (`EDIT APPLIED`, `ALREADY APPLIED` or `NOT FOUND`) and the missing-argument fallback.
  - Before the local run, build an offline classifier for call failures. It sorts them into badly closed strings, plain-quoted values, unparsed calls (which become nudges; 4 in a row end the task) and "applied, then bash error".
  - Experiment 02 candidate: the editor described in prose against one literal template.
  - Parked: spelling out `<|"|>` in the prompt. Untested, and special-token text in a prompt may confuse the template.

### Item 4: The rank-128 E4B adapter

- **Evidence:** the launcher accepts rank 128 (see section 5), and the copy test ran on the competition's vLLM stack. The fix also matters for our heredoc editor: its exactly-once check fails on a dropped letter, just as `edit_file`'s matching does.
- **Decision:**
  1. Rerun the copy test with thinking on, temperature 0.2, the 273-word list and a regression count.
  2. If the fix is partial, build rank-256 and rank-512 SVD versions and compare.
  3. Run a paired E4B agent test, measuring edit-match failures.
  4. Make one early hosted run.

### Item 5: The small-model bonus

- **Evidence (751104, host):**
  - Highest private score among E2B and E4B submissions.
  - The entry must be one of the team's two finals.
  - Same tie-breaking as the main track.
- **Decision:**
  - Keep best 31B plus best E4B as the finals plan, with the 28 Nov rule: E4B only if it is clearly above 6 of 58.
  - Ties probably go to the earlier submission. So submit E4B candidates early, and among equal candidates, select the earlier one.
  - Check the tie-break wording on the rules page.

---

## Sources

### Kaggle (read through the CLI on 2026-11-05)

- All 306 competition discussion topics, cited by number (`https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/<id>`).
- Key notebooks:
  - `verracodeguacas/gemma-4-agent-budget-fit-single-agent`, `flexonafft/gemma-4-budget-aware-coding-agent-v2`, `honghanhhh/gemma-4-baseline-lb-0-24`
  - `dariushafshar/gemma-4-lb-58-tasks-bronze-is-a-124-team-tie`, `dmitriigluzdov/gemma-4-public-agent-ideas-and-evidence`, `dmitriigluzdov/gemma-4-task-soundness-serving-and-evaluation`
  - `leoprovorov/single-agent-anytime-patch`, `hitarthjain0/gemma-4-agent-what-took-lb-0-12-0-24`, `zhukovoleksiy/gemma-4-walkthrough-findings-submission`, `boristown/03-kaggle-agent-optimization`
  - `ryanholbrook/gemma-4-developer-agent-small-model-leaderboard` (output read 2026-11-05)

### Community repos and blogs

- [kawchar85/gemma4-agent-leaderboard](https://github.com/kawchar85/gemma4-agent-leaderboard), [Pilkwang Kim, Part 2](https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/), [Utsav-X-bit/Gemma-4-Agent](https://github.com/Utsav-X-bit/Gemma-4-Agent), [happyc0der/gemma-swe-agent](https://github.com/happyc0der/gemma-swe-agent), [lmassaron/gemma-4-developer-agent](https://github.com/lmassaron/gemma-4-developer-agent), [TechNaom/gemma4-agentic-swe](https://github.com/TechNaom/gemma4-agentic-swe), [damsolanke/gemma4-swe-kit](https://github.com/damsolanke/gemma4-swe-kit), [Zenodo 23813680](https://zenodo.org/records/23813680)

### Research

- [SWE-smith](https://arxiv.org/pdf/2504.21798), [SWE-Gym](https://github.com/SWE-Gym/SWE-Gym), [R2E-Gym](https://arxiv.org/html/2504.07164v1), [Kimi-Dev](https://arxiv.org/pdf/2509.23045), [mini-SWE-agent](https://github.com/swe-agent/mini-swe-agent)
- [LoRA Without Regret](https://huggingface.co/docs/trl/en/lora_without_regret), [On-Policy Distillation](https://thinkingmachines.ai/blog/on-policy-distillation/), [SWE-Replay](https://arxiv.org/pdf/2601.22129)
