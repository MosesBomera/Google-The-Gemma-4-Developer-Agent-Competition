# Experiment 00 Post-Mortem: Single-Agent Minimal Baseline

**Written:** 2026-11-05
**Result:** 0.08 on the public leaderboard
**Leader at the time:** 0.29 (Yurnero)

## Summary

Experiment 00 did what it was built to do: the pipeline works end to end. The package validated, Kaggle accepted it, the run finished inside the 12-hour limit, and it received a score. The score itself is poor. 0.08 is about 5 of 58 public tasks, which ranks roughly 3,343rd to 3,574th of 4,298 teams (the bottom fifth). The median team's best score is 0.15.

We can't say for certain why it scored low. Milestones 2 to 6 (one task end to end, dev-set check, local baseline, failure labels, timing) were skipped so we could submit first, so there are no transcripts, patches or failure labels. The causes below are ranked hypotheses, backed by what other teams have published, not by our own logs. The first experiment 01 task is to make the next run produce the evidence this one didn't.

The most likely cause is a configuration problem rather than the model or the prompt idea. `max_output_tokens: 16384` leaves only 16,384 tokens for the prompt and history. Requests past that limit are rejected, and the task dies. A 5-minute session with a 4,096-token thinking budget is the second most likely cause, because it leaves too few steps for the agent to finish.

## What we submitted

| Setting | Value | What the better-scoring public configs use |
| :--- | :--- | :--- |
| Model | `gemma-4-31b-it-qat-w4a16-ct` | Same |
| Agent shape | One `LlmAgent`, 6 tools, no graph tools | Same (graph tools are unused or banned in the prompt) |
| `max_output_tokens` | **16,384** | 8,192 (some 4,096) |
| `thinking_budget` | 4,096, `include_thoughts: true` | 4,096 at 8 min; 1,536 to 2,048 at shorter caps |
| `temperature` / `top_p` | 0.2 / 0.95 | 0.2 / 0.95 |
| `max_time_minutes` | **5** | 8 |
| `max_tool_calls` | 40 | 28 (32 at most; 36 tested worse) |
| `max_turns` | 60 | 80 |
| `timeout_seconds` | 60 | 240 |
| Prompt | 6-step workflow and 5 rules, with no pacing | Phased call plan with a hard "edit by call 12" deadline, an anti-loop rule, and an edit-failure fallback |

The better-scoring public package is `honghanhhh/gemma-4-baseline-lb-0-24`, adapted from `flexonafft/gemma-4-budget-aware-coding-agent-v2` (0.22). The 0.24 is the author's claim; another team that resubmitted the exact files got 0.17.

## How to read 0.08

**The public leaderboard has 58 tasks.** Every score on the board equals floor(100 × k / 58) / 100 for a whole number k of solved tasks. The value 0.12 (7/58) appears on the board; with 60 tasks it would show as 0.11. So:

| Score | Tasks solved (of 58) |
| :--- | ---: |
| 0.08 (us) | 5 |
| 0.15 (median team best) | 9 |
| 0.22 (60 teams) | 13 |
| 0.24 (7 teams) | 14 |
| 0.29 (leader) | 17 |
| 0.40 (our target) | 23 to 24 |

**One submission is one noisy draw.** The same zip has scored both 0.10 and 0.15 (Pilkwang Kim, Part 2). One team's daily scores spread with a standard deviation of about 1 task (happyc0der). Our 0.08 fits a true rate anywhere from about 0.05 to 0.12.

**Leaderboard scores are each team's best submission.** The leader's 0.29 is the best of 18 submissions. They held 0.24 from 2 Oct until the 18th submission on 29 Oct. Comparing our single draw with someone's best of 18 overstates the gap. It is still a real gap: 5 tasks against a typical 9 to 14.

## What went well

- **The package worked first time.** It validated, ran under the hosted harness, finished inside 12 hours, and scored. Milestones 1 and 7 are done.
- **The submit notebook needs nothing extra.** It uses only the standard library and PyYAML, with no GPU and no wheelhouse. We can reuse it for every later submission.
- **The local grading sandbox is built.** `run-baseline.ipynb` has the scorer-like per-task sandbox (127 of 129 reference patches pass in the original), and the fixed 12-task dev set. It is ready to run, just never run.

## What went wrong

### Process

1. **We have no evidence of our own.** Milestones 2 to 6 were skipped, so the experiment's own rule for choosing experiment 01 (change the one thing behind the largest failure label) can't be applied. Everything below comes from other teams' reports.
2. **We relied on the official best-practice values without checking them.** The harness README says `thinking_budget: 4096` with `max_output_tokens: 16384`, and we copied that into `docs/harness-quick-reference.md` and the submission. Community measurements say that output cap is harmful (see H1). The quick reference needs a correction.
3. **Our harness docs are stale.** Our `HARNESS_README.md` is the 2026-10-06 copy. The scorer has since moved to `swegemma` 0.2.11 and `adk-submission` 0.2.13. The vLLM build was also changed twice without changing its version label. Behaviour changed too: tool errors no longer end the task, `thinking_budget` is now forwarded, and test files are reset before grading.

### Likely technical causes, most likely first

**H1: The prompt ran out of context room (likelihood: high).**
vLLM refuses any request where prompt tokens plus `max_output_tokens` exceed 32,768. With 16,384 reserved for output, a request fails as soon as the history passes 16,384 tokens. We fill context fast:

- the first message (problem statement, rules and a repo tree of up to 200 entries) is roughly 2 to 4k tokens
- each `read_file` can return 10,000 characters (about 2.5k tokens)
- each command output can return 5,000 characters
- `include_thoughts: true` keeps up to 4,096 thinking tokens per turn in the history

Compaction is set to start at 14,336 tokens. One team reports that ADK never compacts within a task, so the history only grows. The harness README says compaction does run, and another team saw it twice in one task. Either way, about 8 to 12 tool calls with file reads would hit the limit. That is before most edits and nearly all verification.

- **Evidence:** TechNaom's config comment says 16,384 "left only half the 32k context for input; pilot overflowed 7x". Pilkwang Kim measured the rule directly: with 8,192 reserved, the request at 24,578 prompt tokens was rejected; with 4,096 reserved, the rejected request had 28,673 against a limit of 28,672.
- **Confirmed by the forum** (read 2026-11-05):
  - 32,768 − 14,336 − 16,384 leaves only 2,048 tokens of headroom before compaction can act (747791).
  - With the 16,384 output reservation, 4 of 27 no-edit tasks died this way (749198).
  - It is "max_output_tokens: 16384 returns a 400 error when the input exceeds 16384 tokens" in one team's failure list (755289).
  - In the 0.2.7 harness, an overflow also discarded any edits already made: 44 of 44 overflowed sessions had empty patches (744692).
  - Another team's first submission, also with 16,384 output, scored exactly 0.08 (748168).
- **Test:** Run the dev set locally with experiment 00 unchanged and count context errors in `logs/`. Then run it again with `max_output_tokens: 8192`.

**H2: The time budget was too tight for the thinking budget (likelihood: high).**
Each request with thinking takes about twice as long as one without (7.2 s against 3.3 s on one GPU). A 5-minute session with 4,096 thinking tokens therefore allows few steps. Evidence:

- lmassaron's 5.5-minute, 1,536-thinking config timed out on 38 of 60 local tasks.
- Uncapped thinking with a 5-minute cap timed out on 15 of 22 tasks and scored 0.05 hosted.
- In 129 local runs, only about half the fixes Gemma eventually finds are in the file after 4 minutes (matterhorn3838).

The configs that score 0.17 to 0.24 all use 8 minutes and 28 calls.

- **Test:** Count `budget-exhausted` failures in the local run.

**H3: The prompt has no pacing (likelihood: medium).**
Our prompt says what to do, but not by when. Runs with no source edit by call 12 fail 87% of the time (matterhorn3838). The best public prompts budget the calls explicitly:

| Calls | Phase |
| :--- | :--- |
| 1 to 8 | Locate |
| 9 to 12 | Edit, with an edit required by call 12 |
| 13 to 20 | Verify |
| After 20 | No new exploration |

They also add a no-repeat rule, a fallback after two failed `edit_file` calls, and a final `git status && git diff` check.

- **Test:** In the local transcripts, find the call number of the first edit and count looping runs.

**H4: Repeat loops and malformed tool calls (likelihood: medium).**
Without strong reasoning, Gemma 4 repeats identical calls. In one 22-task study, 11 runs had streaks of 20 or more identical calls. About 14 to 16% of its tool calls are malformed. Low temperature makes verbatim loops more likely (happyc0der). Our prompt has no anti-loop rule.

- **Test:** Count duplicate calls and `FileEditError` or validation errors per trajectory.

**H5: The 60-second command timeout (likelihood: low).**
Targeted tests on 2 vCPUs usually finish well inside 60 seconds. But collecting a large test file, or running one slow test, can exceed it. The public configs use 240 s.

- **Test:** Count `TimeoutExceeded` in the logs. The run notebook already counts these.

**H6: Bad luck (always partly true).**
Repeated submissions of identical files vary by about 1.4 to 1.8 tasks (standard deviation). The best public config averages 10 of 58 over 10 draws (Dariush Afshar, Dmitrii Gluzdov notebooks). Our 5 is 3 or more standard deviations below that, so luck explains only a small part of it.

## Lessons

1. **Submitting first was right; skipping the evidence was not.** Results take a median of about 20 hours from submission to the leaderboard, so a submission should go out early. The local run should happen while it waits, not instead of it.
2. **Check official recommendations against measurements.** The harness README's sample values are a smoke test, and its best-practice values can be wrong. Prefer settings that have scored on the hosted leaderboard.
3. **Context and time are the real constraints.** Model quality is not the bottleneck at this level. Prompt plus output must fit in 32k, and 120 tasks must fit in 12 hours. Every setting should be checked against both.
4. **Expect about 1 task of noise per submission.** A change worth 1 to 2 tasks can't be confirmed from one leaderboard result. Judge changes with paired local runs and use the leaderboard to confirm.

## Actions for experiment 01

| # | Action | Why |
| :--- | :--- | :--- |
| 1 | Run the experiment 00 package on the dev set locally (milestones 4 to 6) and label failures | Turns H1 to H5 from guesses into counts. About 75 minutes on L4x4 |
| 2 | Set `max_output_tokens` to 8,192 | Fixes H1 cheaply. Every scored community config uses 8,192 or lower |
| 3 | Move to the configuration that has scored repeatedly (28 calls, 80 turns, 240 s command timeout, thinking 4,096), with a 7-minute cap instead of 8 | Fixes H2 and H5, and puts us at the community's starting point. 8 minutes leaves only about an hour of margin on the 12-hour limit |
| 4 | Rewrite the prompt with a call plan, an edit deadline, a no-repeat rule, an edit-failure fallback and a final diff check | Fixes H3 and H4 |
| 5 | Project the 120-task runtime from the local timings before submitting. Apply the green, amber and red gate in the way-forward report (milestone 5); it replaced the earlier "under about 10.5 hours" | Running past 12 hours scores nothing, with no partial credit |
| 6 | Correct the 16,384 advice in `docs/harness-quick-reference.md`, and download the current `HARNESS_README.md` | Process gap 2 and 3 |
| 7 | Fill in the experiment 00 spec's Results table: leaderboard 0.08; every other row "not measured" | Keeps the record honest |

The plan for experiment 01 is in [way-forward-report.md](way-forward-report.md), and the ideas for moving towards 0.40 are in [ideas-to-0.40.md](ideas-to-0.40.md).

## Sources

This was first written from public mirrors and write-ups, because Kaggle's web pages load with JavaScript. Later the same day the Kaggle CLI was authenticated, and the key discussion threads were read directly; they are summarised in the [way-forward report](way-forward-report.md#3-what-the-community-has-learned). Public mirrors and write-ups used:

- Leaderboard snapshot of 2026-11-01 (4,298 teams) and per-team history: [kawchar85/gemma4-agent-leaderboard](https://github.com/kawchar85/gemma4-agent-leaderboard), also cross-checked with [CLIST standings](https://clist.by/standings/google-the-gemma-4-developer-agent-competition-coding-artificial-intelligence-custom-metric-70662440/)
- Measurement study, the context-admission rule, and same-zip variance: [Pilkwang Kim, Part 2](https://pilkwangkim.github.io/posts/Gemma-4-Developer-Agent-Part-2-Measuring-an-Agent-While-Its-Evaluator-Moved/)
- Playbook that summarises Kaggle discussions and public notebooks: [Utsav-X-bit/Gemma-4-Agent](https://github.com/Utsav-X-bit/Gemma-4-Agent)
- Daily leaderboard history, loops, and temperature: [happyc0der/gemma-swe-agent](https://github.com/happyc0der/gemma-swe-agent)
- Context-overflow comment: [TechNaom/gemma4-agentic-swe](https://github.com/TechNaom/gemma4-agentic-swe)
- Timeout-dominated local runs: [lmassaron/gemma-4-developer-agent](https://github.com/lmassaron/gemma-4-developer-agent)
