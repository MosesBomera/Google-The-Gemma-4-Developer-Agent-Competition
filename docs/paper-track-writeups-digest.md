# Paper Track Writeups: Digest

**Last updated:** 2026-11-13

A digest of the writeups submitted to the sister competition, the Gemma 4 Developer Agent Paper Track. It closed on 2026-11-12. Use it with [promising-ideas-and-things-not-to-try.md](promising-ideas-and-things-not-to-try.md): that file covers the forum and notebooks up to 2026-11-05, and this one covers the papers.

## How this was compiled

- **Harvest:** 1,488 published writeups, all from the paper track (competition id 163111), pulled on 2026-11-13.
  - The hackathon writeup list and CSV export return 403 ("only hosts, judges, or teammates").
  - The Kaggle search API does return them with full text: `ListEntities` with document type `TOPIC`, discussion filter `write_up_inclusion_type = INCLUDE` and `write_up_types = [HACKATHON_PROJECT]`, page size 100. Nine queries saturated at 1,488.
- **Triage:** writeup authors were matched by username to the main leaderboard of 2026-11-13. 823 writeups come from people on it. Every writeup from a 0.24 team (7 teams) and every one from a 0.22 team (28 writeups) was read at abstract level, and about 15 that report interventions were read in full. All 1,488 were scanned automatically for score claims and paired win/loss counts.
- **Not found:** neither rank 1 (Yurnero, 0.29) nor rank 2 published a writeup under a matching username. Several strong teams say their best configuration stays private until 2 December (125981, 126068, 124353).

Numbers like (125691) are writeup ids. Each writeup's link is in the [sources table](#sources). Results are as reported by their authors.

---

## 1. The leaderboard is noisier than we assumed

Every team that resubmitted identical bytes got a spread of several tasks. All figures are tasks solved out of 58.

| Writeup | Bundle | Draws | Each draw | Max | Min | Mean | SD |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: |
| Every Token Costs Time (125691) | Base agent, same zip | 5 | 13, 10, 9, 8, 7 | 13 | 7 | 9.4 | 2.3 |
| Clean-161 (126092) | Budget-Fit public bundle | 15 | 12, 11×4, 10×4, 9×3, 8×2, 7 | 12 | 7 | 9.7 | 1.4 |
| Clean-161 (126092) | Budget-Aware v2, version 10 | 20 | 13, 12, 11×3, 10×4, 9×4, 8×3, 7×4 | 13 | 7 | 9.3 | 1.8 |
| Capability Without Reliability (125365) | v3: 28 calls, 8 minutes | 5 | 14, 11, 10, 10, 9 | 14 | 9 | 10.8 | 1.9 |
| What Moves a 4-Bit Coding Agent (126171) | `fit`: 28 calls, 8 minutes | 3 | 13, 10, 9 | 13 | 9 | 10.7 | 2.1 |
| Thirteen, Then Nine (126000) | Same zip | 2 | 13, 9 | 13 | 9 | 11.0 | 2.8 |
| Spend the Clock (125159) | Byte-identical bundle | 3 | 12, 11, 8 | 12 | 8 | 10.3 | 2.1 |
| Spending a Fixed Clock (124762) | 28 calls, 8 minutes | 4 | 12, 12, 11, 10 | 12 | 10 | 11.2 | 1.0 |
| Find Early, Commit Late (124436) | Own 28-call, 8-minute bundle | 3 | 12, 11, 9 | 12 | 9 | 10.7 | 1.5 |
| Find Early, Commit Late (124436) | Public 0.24 bundle, byte replica | 2 | 14, 9 | 14 | 9 | 11.5 | 3.5 |
| When the Harness Holds the Agent Back (126190) | Public 0.24 bundle, byte copy | 2 | 14, 7 | 14 | 7 | 10.5 | 4.9 |
| **Pooled, excluding the two 0.24 replica rows** | | **60** | | **14** | **7** | | **1.7** |

How to read it:
- **SD** is the sample SD. With 2 or 3 draws it is rough.
- **Pooled SD** is the within-bundle SD pooled over 51 degrees of freedom.
- **Converting scores:** score = ⌊100k/58⌋/100, so 0.12 = 7, 0.15 = 9, 0.17 = 10, 0.18 = 11, 0.20 = 12, 0.22 = 13 and 0.24 = 14. 125365 reported 0.19 and 0.16, which aren't possible scores, so its own task counts (11, and about 10) are used.
- **Selected draws:** each 0.24 replica row includes the original author's 14, a draw that became known because it was high. Those rows are left out of the pooled SD. They may be the same public bundle.
- **125691:** only its five identical draws are shown. Its "9 draws, mean 9.7, SD 1.9" adds near-identical variants: a 9-minute cap (12, 9), a 30-call cap (10) and a 300 s command timeout (9).
- **Left out:** the 10-draw Budget-Fit census cited in 125691 (range 8 to 11, mean 0.166) gives no per-draw values. Clean-161's 15 copies of the same bundle cover it.

- **The consensus is a same-bundle SD of about 1.5 to 2.1 tasks** (124353, 125838, 125981). The pooled figure from the table is 1.7.
- **Telling apart two bundles 2 tasks apart takes about 12 to 14 draws of each** (124353, 125981). A gap of about 5 tasks between two single draws is needed before chance drops to 5% (125691).
- **The 0.22 to 0.24 band is mostly the upper tail of bundles whose mean is about 0.17 to 0.19.** One paper reads the board as best-of-n selection (124875).

**What this means for us.**
- Our draws so far are P2 13, P3 8, B 9 and exp01 8 and 9. They fit a single mean of about 9.5 to 10.5.
- P2's second draw can't settle 8 minutes against 7, and the reading table in report section 3.1 is sharper than one draw can support.
- The private score comes from the same run as the public score, on the other half of the roughly 120 tasks, so every submission already holds its private draw. This is our inference, not something a writeup tested.
  - Pick final submissions on the pooled mean of each bundle, not on its best single draw.
  - If run-level effects such as host speed move both halves together, a high public draw also predicts a slightly higher private one. In that case keeping P2's 13 draw as one of the two finals costs nothing and may help.

## 2. What failed across many teams

These line up against ideas in our own plan (report section 4).

| Idea | What the papers found | Effect on our plan |
| :--- | :--- | :--- |
| Lower thinking budget | A public submission with thinking 512 scored 0.17, the same as its control (124688). Halving thinking from 4,096 to 2,048 halved empty patches and gained no solves (125199). The time saved goes to more exploration, not to more solves | **T1 (thinking 1,024) is likely null.** Don't give it a slot alone |
| Prompt rules on timing ("edit by call N", "check the clock") | Ignored. The median first edit stayed near call 12 under every prompt (125199). Rules about judgement or pacing aren't followed; rules about form are (125365). System-prompt rules show up in 78 of 1,327 thoughts (125536) | **DH6 (patch by call 4) as a prompt rule is unlikely to change behaviour** |
| Multi-agent pipelines | Tied or lost in every matched test. One used 2.4 times the tokens (125981). Pipelines made their first edit near call 20, against call 10 for one agent (124762). ADK 1.36 compaction crashes a `ParallelAgent` (125199) | DH2, DH5 and DH7 go down |
| LoRA on the 31B | 14 adapters, none beyond noise (125465). 3 of 58 against 8 for the base (126000). 15 against 29 (124660). Any adapter adds 11 to 13% decode time whatever its shape, so it has to cut tokens per task by about 10% just to break even (125691). Only volume SFT on 2,377 trajectories reported a local gain, 12 to 17 of 129 (forum 755677, via 125365) | Confirms "LoRA: set aside" |
| Better localization and code-graph tools | Large retrieval gains, no end-to-end gain. Given the exact locations to change, the 31B solved 23 of 40, the same as without them (125797). It reaches a file the fix changes in 89% of attempts (126068) | M1 (issue-aware first stage) goes down |
| Showing tests or reproducing first | Tests printed at no call cost: 46 against 45 (124875). Reproducing first: 75 against 75 (126010) | M2 (background test oracle) goes down |
| Turning compaction off | +1.3 points, 95% CI −4.7 to +7.5. Run length explains most of the "compaction cliff" (125712). Dropping replayed thoughts: −2 tasks, because the model re-derived its reasoning with 58% more tokens (125691) | Don't chase compaction directly |
| Two attempts with a picker | An offline upper bound of +2 per 37, but two full attempts don't fit the 31B's budget (125365). Parallel best-of-2: null (125199) | Not viable |
| Temperature | Controls the `edit_file` failure rate (40% at 0, 5% at 0.5) but not solves (125583) | DH4 stays low |

## 3. Ideas worth trying

### 3.1 Have the agent write down the exact names before it edits

This is the best-backed idea we haven't tried yet.

- **The agent's most common mistake is guessing details the issue never spells out.** It usually finds the right file. Where it goes wrong is the details:
  - about half of wrong fixes used a different function name, error message or behaviour from the one the hidden tests check, and the issue never said which was wanted (124875);
  - another study found the same in 28 of 57 failures (124894);
  - in 53% of failures, the agent had already changed the right file (126068);
  - 43% of the public tasks describe the problem in 40 words or fewer, often just a title and a link the agent can't open (120102).
- **Closing that gap would be worth a lot.** One team told the model exactly what the hidden tests check. On the tasks where that mattered, it solved 26 more out of every 100, while a meaningless line of the same length made no difference. A repeat on 120 new tasks gave about the same (125701). We can't do this in the competition, because the tests are hidden, but it shows how much is lost here.
- **One team tried a cheap stand-in, and it looked promising.** Before its first edit, the agent writes down every name the tests might use, copying the spelling of nearby code when the issue doesn't give one. It solved 3 more tasks out of 37 and lost none (124688). That could still be luck, and more of its runs hit the time limit.

  The team's exact instruction: *before the first edit, write /tmp/names.txt with every name the tests could use, taking neighbouring code's spelling where the issue gives none.*
- **Our L version (the change list) is the same kind of idea.** Rebuild it on 8 minutes with this wording, as L8. It goes straight at the agent's most common mistake.

### 3.2 Show the agent what to do instead of telling it

- **The short reply the agent gets back after each step changes what it does next.**
  - A line in that reply saying "if this passed, submit now" doubled how often the agent submitted a correct fix, from 17 to 34 times in 100 (125536).
  - A short list of likely places to look, shown the same way, more than doubled how often the agent opened the right function: 103 times in 140, against 47. Written as a rule in the instructions instead, it did nothing: 36 in 140.
- **An opening line that names one specific action also works.** "FIRST ACTION: your very first step must be …" was followed in 74 of 74 runs. The same step written as item 0 of a numbered list was skipped in 11 of 12 (125536).
- **Fill-in templates get used; general rules get ignored** (118971). The agent took suggestions to look at a file 70% of the time, and suggestions to make an edit only 0 to 9% of the time (124875).
- **Caveat:** none of these, on its own, made the agent solve more tasks (13 to 18 of 50 in 125536).
- **How we'd use it:** to deliver the names step from 3.1. Make that step a named first action once the right file is open, or a template to fill in, rather than one more rule in a list.

### 3.3 Keeping the issue in view (C8) makes sense

- When a task runs long, the system squeezes the conversation into a short summary to save space. One team found that the summary dropped the original issue every time: 357 times out of 357 (125536).
- C8 copies the issue into the agent's standing instructions, which never get summarised, so the agent can't lose it.
- Runs that never needed a summary solved 63% of tasks, against 36% for runs that did (125691). Most of that gap comes from long runs failing more often anyway (125712), so don't expect the full difference.

### 3.4 A sharper local test: use the tasks the agent sometimes solves

- **Only tasks with mixed results can tell two versions apart.** A task the agent always solves, or never solves, comes out the same for any version. In one study only 12 of 31 tasks ever changed result over 26 runs (125199); in another, 29 of 147 (125691).
- **One team published how often each task gets solved,** measured over 7 to 10 runs per task, for 110 public tasks and 580 tasks from other projects (126068). Testing only on the mixed-result tasks would give clearer answers for each hour of GPU time.
- **The hidden tasks seem to need bigger fixes.** Fixes that touch one file are solved 41% of the time, and wider fixes 15% (126079). This matches our E7. A test set should lean toward fixes that touch several files.
- **Caveat:** no team found a local test that predicts leaderboard scores. Four separate copies of the scoring setup, built by three teams, agreed with each other (30 to 41% solved) but not with the leaderboard (16%) (126079).

### 3.5 Problems the papers found that our versions already avoid

- **The agent submitting over and over.** Submitting doesn't end a task; the task ends the first time the agent replies without asking to use a tool. One team's instructions said that submitting ends the work, and some runs then submitted 28, 64 and 82 times until the time ran out (126190). P2's instructions already describe it correctly: after submitting, reply with one short sentence, and that ends the task.
- **What happens when time runs out.** One paper says a run that hits the time limit never counts as solved, even with a fix in place (125723). Another says the code is graded as it stands when time runs out (125199). Our own runs agree with the second: 1 of 14 runs that hit the time limit was still solved.
- **The built-in edit tool breaking.** Several teams found that the agent often garbles what it sends to the built-in edit tool (125199, 125536, 125723). Our versions already avoid this by having the agent edit files with a short script instead.

## 4. Released resources

| Resource | What it is | Where |
| :--- | :--- | :--- |
| Repair record (126068) | 32,085 attempts on 1,467 tasks, per-task pass rates, and a grader check | Linked from the writeup |
| Git History Gym (120458) | 366 verified practice tasks from seven projects whose dependencies ship in the sandbox, plus agent runs and LocBench-129 | Kaggle datasets `muhammedidris28/git-history-gym`, `gemma4-agent-runs`, `locbench-129` |
| Clean-161 (126092) | 161 tasks that pass with their gold patch, 50 of them post-release from 42 repositories, a paired runner and a 12-hour runtime simulator | Kaggle dataset `jerrydjin/unseen52-offline-swe` |
| B4 (125691) | 71 held-out tasks from 61 unused repositories, validated in the competition image | Linked from the writeup |
| kaggle-glassbox (125981) | Capture proxy, mid-run replay and fork, noise and A/A tools, 3,985 task attempts | github.com/rathko/kaggle-glassbox |
| G4DA-Sound (126230) | Date-resolved environment builder, clock calibration, 12-hour risk projector | Linked from the writeup |

## Sources

Base URL: `https://www.kaggle.com/competitions/gemma-4-developer-agent-paper/writeups/<slug>`. Score is the author's team's main-board score on 2026-11-13.

| Id | Score | Slug | Title |
| :--- | :--- | :--- | :--- |
| 119938 | 0.24 | where-to-edit-auditing-and-repairing-code-graphs | Where to Edit? |
| 120458 | 0.24 | new-writeup-1792515810319 | Git History as a Gym |
| 125365 | 0.24 | capability-without-reliability | Capability Without Reliability |
| 124353 | 0.24 | new-writeup-1793995721556 | What Moves a Gemma 4 Coding Agent? |
| 125797 | 0.24 | collapsed-code-embeddings | Collapsed Code Embeddings |
| 124875 | 0.24 | moving-failures-around | Moving Failures Around |
| 125981 | 0.24 | new-writeup-1794498900936 | Two Old GPUs and a Glass Box |
| 126171 | 0.22 | new-writeup-1794518041093 | What Moves a 4-Bit Coding Agent |
| 126092 | 0.22 | clean-161-an-offline-benchmark-and-paired-protoco | Clean-161 |
| 125691 | 0.22 | new-writeup-1794445004241 | Every Token Costs Time |
| 126000 | 0.22 | thirteen-then-nine | Thirteen, Then Nine |
| 126079 | 0.22 | replicas-agree-the-leaderboard-does-not-auditing | Replicas Agree, the Leaderboard Does Not |
| 120102 | 0.22 | specification-starvation | Specification Starvation |
| 124894 | 0.22 | does-gemma-4-have-adhd-a-differential-diagnosis-o | Does Gemma 4 Have ADHD? |
| 125465 | 0.22 | distilling-a-gemma-4-swe-agent-with-lora | Distilling a Gemma 4 SWE Agent with LoRA |
| 124660 | 0.22 | loss-down-loops-up | Loss Down, Loops Up |
| 126230 | 0.22 | g4da-sound-an-audited-clock-calibrated-benchmark | G4DA-Sound |
| 125838 | 0.22 | how-much-of-a-coding-agent-rank-is-re-run-noise | How Much of a Coding-Agent Rank Is Re-run Noise? |
| 124688 | 0.20 | what-does-not-move-a-31b-coding-agent-noise-null | What Does Not Move a 31B Coding Agent |
| 125536 | 0.20 | instructions-lose-to-interfaces-what-steers-gemma | Instructions Lose to Interfaces |
| 125159 | 0.20 | new-writeup-1794283195158 | Spend the Clock, Not the Calls |
| 125701 | 0.20 | new-writeup-1794450125733 | Punctual but Uninformed |
| 124436 | 0.20 | find-early-commit-late | Find Early, Commit Late |
| 124762 | 0.20 | new-writeup-1794182248151 | Spending a Fixed Clock |
| 126068 | 0.20 | the-gemma-4-repair-record-26131-graded-attempts | The Gemma 4 Repair Record |
| 125583 | 0.20 | small-rules-big-loops-what-actually-moves-a-gemm | Small Rules, Big Loops |
| 126010 | 0.20 | knowing-the-bug-is-not-landing-the-fix | Knowing the Bug Is Not Landing the Fix |
| 125723 | 0.18 | new-writeup-1794455432225 | Under the Clock |
| 125199 | 0.17 | new-writeup-1794298394962 | Fix the Tool Layer, Then Watch the Clock |
| 126190 | 0.17 | when-the-harness-holds-the-agent-back | When the Harness Holds the Agent Back |
| 118971 | 0.17 | new-writeup-1791887340703 | Templates Stick, Rules Don't |
| 125712 | 0.15 | most-of-the-compaction-cliff-is-run-length | Most of the Compaction Cliff Is Run Length |
