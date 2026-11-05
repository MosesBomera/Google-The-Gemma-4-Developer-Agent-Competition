# Ideas Note: From 0.08 to 0.40

**Written:** 2026-11-05, 27 days before the final deadline (2026-12-02)
**Revised:** 2026-11-05, after reading all 306 forum threads and the public notebooks. The digest is in [docs/promising-ideas-and-things-not-to-try.md](../../docs/promising-ideas-and-things-not-to-try.md). Revised again the same day with the results of a source-code review; see [way-forward-report.md, section 11](way-forward-report.md#11-follow-ups-from-the-2026-11-05-review).

**Principle:** we can't win with only what is public. The public recipe is our baseline. On top of it we try untested ideas, and keep only those that pass the paired-run gate.

## The target, read correctly

The public leaderboard has 58 tasks (see [post-mortem.md](post-mortem.md#how-to-read-008)). Showing 0.40 needs 23 to 24 solved tasks. We solved 5.

**Most leaderboard scores are lucky draws.** The same files score differently on every submission:

| Package | Solved per submission (of 58) | Mean | Source |
| :--- | :--- | ---: | :--- |
| Budget-Fit, the most-run public config | 8 to 11 over 10 submissions | 10.0 (0.17) | Dariush Afshar, Dmitrii Gluzdov notebooks |
| Budget-Aware v2 | 7, 7, 9, 11, 13 | 8.7 (0.15) | Same |
| Analyzer plus coder | 4, 6, 7 | 5.7 (0.10) | Same |
| The "LB 0.24" files, resubmitted | 7 and 9 | 8 (0.14) | Dariush Afshar |

So the best public recipe is worth about 10 tasks on average, and the 0.22 to 0.24 scores are its good days. The leader's 17 is about 4 standard deviations above that, so it is probably a genuinely better agent.

**The private leaderboard is a separate set of about 60 tasks, and it decides prizes.** Our private score will be the better of our two selected submissions (thread 752220, staff). The goal is a higher average, not the luckiest public draw.

| Goal | Average solved | Score | How hard |
| :--- | ---: | :--- | :--- |
| Match the public recipe | 10 | 0.17 | Experiment 01 should get here |
| Top 10 today | 13 to 14 | 0.22 to 0.24 | Needs a real improvement over the public recipe |
| The leader | 17 | 0.29 | No published method gets there |
| 0.40 | 23 | 0.40 | 2.3× the best public average. Very unlikely before 2 Dec |

## Where tasks are lost

Measured by several teams on the public tasks:

```
58 public tasks
├── Out of reach for every agent tried (~40%)        ← 64 of 114 sound tasks were solved by no config; 48 of 123 by no model, including stronger ones
├── Right file found, but the fix is wrong (~45% of failures) ← the largest bucket: an edit within 20 lines of the reference fix, but incorrect
├── Right file found, never edited (~25% of failures)   ← ran out of calls or time while reading
├── Edited the wrong file (~20% of failures)
└── Lost to mechanics                                   ← overflow, compaction, edit_file serialization, loops, timeouts
```

Sources: 751596 for the failure split; 747168 and the Gluzdov dataset for unsolved tasks.

**Localization is not the problem.** The right file appears by call 2 in most runs.

**Stronger models don't fix it.** DeepSeek V4 Pro and Qwen3.6-27B, run through the same harness, solved only 4 to 5 more tasks of 124 (747168). The ceiling comes from the 32k context, compaction, the call budget and the sparse task statements.

**The gain is in committing early and fixing correctly.**
- Runs that stayed at 14 or fewer tool calls resolved 52% of the time; runs that went on to 15 to 20 calls resolved 5% (Gluzdov, 692 runs).
- First edit by call 12: 66% solved; first edit at calls 13 to 20: 33% (749198).

## Levers, in the order to try them

Task gains are rough estimates of the average on 58 public tasks.

### A. Stop losing tasks to mechanics: +4 to +6 (to about 10 to 11, 0.17 to 0.19)

This is experiment 01. It reaches the public recipe's average.

| Change | Evidence |
| :--- | :--- |
| `max_output_tokens` 16,384 → 8,192 | At 16,384, prompt plus output overflows once the history passes 16k, and the task dies. Confirmed by five teams (747791, 749198, 755289) |
| 7 min, 28 calls, 80 turns, 240 s command timeout, thinking 4,096, `include_thoughts: true` | The Budget-Fit shape, with 1 minute less for runtime safety. Thinking off cost 28 of 129; `include_thoughts: false` cost 16 (746250) |
| Call plan with a hard edit deadline by call 12 | No-edit tasks fell from 38% to 12% (749198) |
| Multi-line edits through a `python3` heredoc in `run_command` (assert the old text occurs once, replace, write) | `edit_file` failed on 43% of calls in one study, and loops on the broken call. The heredoc route had 11% failures (747923, 756051). Mechanism: when Gemma closes a string with a backtick instead of `<|"|>`, the parser swallows the next argument. A one-argument tool can't lose an argument |
| **Ours, untested:** make the heredoc idempotent: it prints `EDIT APPLIED`, `ALREADY APPLIED` or `NOT FOUND` | A stray backtick at the end of the command applies the edit, then bash reports an error. The model retries, and the exactly-once check fails confusingly. Tested offline |
| **Ours, untested:** if a tool reports a missing argument, switch to the heredoc | The failure is in how the token is emitted, not in the content, so an identical retry fails the same way (51 times in 756051) |
| **Ours, untested:** when unsure what has been done, check the working-tree status and diff first | After compaction the summary often says nothing was done; the diff is the true record |
| Describe commands in prose; no literal command examples | Literal examples gave 31% malformed tool names against 5% (745143) |
| Pipe test output through `tail -40` | Output is cut at 5,000 characters, and the failure is at the bottom |
| Final working-tree check, then `submit_patch` | Catches empty patches and stray files |

### B. Keep the context small and the clock free: +1 to +2

- **Stay under the 14,336-token compaction threshold.** Compaction summaries drop every tool call and result (754783), and the agent restarts. Use narrow `grep -n` with context lines, `read_file` with both line numbers, no restating files, and `head` on long outputs.
- **Ours, untested: a state line in the thinking.** Compaction runs about 9 times per task (753225). ADK's summariser keeps text parts, and thoughts are text parts, so a one-line state at the start of each thinking step should survive compaction. It must go in the thinking: visible text next to a tool call triggers a chat-template bug (744844). Before the A/B, confirm locally that the summaries contain the thinking.
- **Batch exploration into one command.** One `git grep -n` across several tokens replaced 7 separate calls in one notebook. Listing candidate files first covers twice as many tasks as reading the first hit (747980).
- **Leave out sub-agents and graph tools.** A single agent solved 27 of 70 against 16 for a two-agent setup, and was 43% faster on rich (Gluzdov). Graph answers average about 5,800 characters.
- **Thinking 2,048 against 4,096: A/B it.** Locally the quality is the same (50 against 48 of 129), but one leaderboard pair went 0.15 against 0.18 (noise-level).

### C. Make the fix match the maintainers' tests: +1 to +3, the biggest unknown

The largest failure bucket is the right place with the wrong fix.
- **Copy the contract from the issue.** Use the exact names, messages, status codes and parameters the issue states. Hidden tests check exact strings (748482).
- **Fix every twin.** Sync and async variants, `get` and `__getitem__`, re-exports, other constructors (from the 0.24-claim notebooks).
- **Read the tests beside the code.** They show naming conventions and expected messages.
- **Run one targeted test file, `-x -q`.** Make one repair, then submit. "A red local test is not the grader."
- **Be honest about the limit.** The evidence says prompt wording barely binds: an empty prompt scored 43 against 44 (747857). Only try these with paired local runs.

### D. LoRA: low expected value, and expensive

Downgraded after reading every LoRA thread.

- **What has already failed:**
  - Rejection-sampling on Gemma's own successful runs: tied or lost (751596, 753793). This was the variant the first version of this note called untested.
  - Teacher distillation from Qwen3-Coder-480B and DeepSeek V4 Flash runs: 31 to 37 of 98, against 38 for the base prompt (751596).
  - Gold-patch SFT, E4B SFT, and E2B LoRA at 0.03 to 0.06 public.
- **Why it struggles:**
  - Adapters cost 11 to 29% speed (749191, 755677).
  - Stronger teachers only beat Gemma by a few tasks in this harness, so there is little to distil (747168).
  - Training costs about 9 A100-hours per epoch on 200 trajectories (750974).
- **What is still untested:** on-policy RFT plus DPO over 4 to 8 samples per task, with efficiency filtering (Munal Singh's plan, 751596); and RL.
- **Verdict:** only with a spare A100 or H100 and after A to C are in. Expect 0 to +2 tasks.

### E. Leaderboard play and the small-model bonus

- **The second final pick should be a different agent.** A near-copy of your best adds about 0.8 expected private tasks; an unrelated agent 2 tasks worse on public adds about 1.0 (Dariush Afshar).
- **The small-model bonus is our most reachable prize.** $10,000 for the best E2B or E4B private score.
  - Its public board tops out at 0.10 (6 of 58), shared by 12 teams; 55 more sit at 0.08 (snapshot 2026-11-04, 625 teams).
  - Scaffolding helps E4B (10.0% → 15.4% locally).
  - A training-free rank-128 adapter fixes E4B's dropped-letter copying bug, which breaks exact-match edits: 15 failures in 18 down to 1 (753277). The scorer's launcher accepts rank 128 (and 256 and 512). Untested by anyone: whether the fix holds with thinking on in an agent run, and whether a higher rank fixes more.
  - The private score is the better of our two finals, so using the second slot on E4B costs our main-track score almost nothing; it gives up only the diversification above.
  - The entry must be one of our two finals, and the main track's tie-breaking applies (751104). Ties probably go to the earlier submission, so we must beat every other E4B team outright, and our E4B candidate should be submitted early. On 28 Nov, keep E4B only if it is clearly above 6 of 58.
  - Main-track prizes need a top-3 private score, which is far beyond any public recipe.
- **Use every daily slot, and judge by averages.** Resubmit your best config at least once.

## The combined path

| Step | Average solved | Score | Confidence |
| :--- | ---: | :--- | :--- |
| Now | 5 | 0.08 | Measured, one draw |
| A: mechanics (experiment 01) | 10 to 11 | 0.17 to 0.19 | High; the public recipe's average |
| + B: context and clock | 11 to 12 | 0.19 to 0.21 | Medium |
| + C: fix quality | 12 to 14 | 0.20 to 0.24 | Low to medium; prompts bind weakly |
| + D: LoRA, if attempted | 12 to 15 | 0.20 to 0.26 | Low |
| 0.40 | 23 | 0.40 | Not supported by any evidence |

**Honest read:**
- A realistic target for the private leaderboard is an average of 11 to 13 tasks (0.19 to 0.22). One public draw of 0.24 or so is quite possible on a good day.
- 0.40 isn't reachable with any method anyone has published. Treat it as a direction, not a plan.
- The better prize bet is an E4B entry in our second final slot, aimed at the $10,000 small-model bonus.
