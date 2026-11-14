# Experiment 03: Report

**Last updated:** 2026-11-14.

This is the one report for experiment 03. It replaces four earlier files, which remain in git history:
- the brainstorm report of 2026-11-07;
- the novel-ideas report of 2026-11-10;
- the dark-horse report of 2026-11-11;
- the running results log, `results.md`.

Older notebooks and scripts that mention `results.md` mean this file.

**How to read it:**
- Sections 1 to 4 are the part to follow: where we stand, what we've learned, the plan, and the ideas.
- The appendix keeps the records behind them: bundles, hashes, submissions, each experiment's detail, and background.

---

## 1. Where we stand

**Best score: P2, 0.22 (13 of 58), submitted 2026-11-11.** P2 is arm B with an 8-minute cap instead of 7. **Resubmitted byte for byte, P2 drew 9.** P3, with 9 minutes, drew 8. So the 13 was mostly luck. Apart from that one draw, every working bundle we have submitted drew 7 to 9. The 13 still stands on the public board (section 3.1).

**Our leaderboard history.** Score = floor(100 × solved / 58) / 100, so one task is worth about 0.017.

| Date | Submission | What it is | Score |
| :--- | :--- | :--- | :--- |
| 11-05 | Experiment 01, draw 1 | The Budget-Fit line: 28 calls, 7 minutes, thinking 4096 | 0.13 (8) |
| 11-06 | Experiment 01, draw 2 | The same bundle | 0.15 (9) |
| 11-07 | D | Checking toolkit, with a command-format defect | 0.08 (5) |
| 11-08 | D3 | Toolkit fixed, 36 calls | 0.13 (8) |
| 11-09 | B | Pacing prompt, thinking 2048, 28 calls, 7 minutes | 0.15 (9) |
| 11-10 | P1 | B with an issue check in place of pytest | 0.12 (7) |
| 11-11 | **P2** | **B with 8 minutes** | **0.22 (13)** |
| 11-12 | P3 | B with 9 minutes | 0.13 (8) |
| 11-13 | P2, draw 2 | P2 again, byte for byte | 0.15 (9) |

The public board on 2026-11-10 (forum topic 757588) had:
- 1 team at 0.29;
- 11 teams at 0.24;
- 74 teams at 0.22;
- 416 teams at 0.20;
- a median of 0.15.

**Built but not submitted:**

| Bundle | What it is | Why it hasn't had a slot |
| :--- | :--- | :--- |
| **C, memory** | B plus a state line at the start of every thinking step, and the issue pinned at the end of the prompt with `{problem_description}` | It was waiting for its gate, the 37-task large-fix comparison (E8), which was cancelled on 2026-11-11 for GPU quota. It is on 7 minutes, so it was rebuilt on 8 as C8 |
| **C8, memory on 8 minutes** | C with `max_time_minutes` 8, which is also P2 plus C's two prompt changes | Built 2026-11-12. Its 6-task test (E10) solved the same 3 tasks as B. The issue arrives and nothing breaks. The time check failed as written, and all of the excess came from one runaway closing message after the patch was submitted. Its slot waits for your decision |
| **L, change list** | B plus a change list before the first edit, one search for the changed names afterwards, and whole-function edits | Same as C: waiting for E8, never run on a GPU, and on 7 minutes |
| P1b, no test suite | B without the pytest step | Dropped on 2026-11-11, because an effect of 1 or 2 tasks can't be read on the leaderboard |

**Settled since the last update:**
- **P2's second draw,** submitted 2026-11-13 as ref `58301699`, drew 9 (seen 2026-11-14). Its reading is in section 3.1.
- **The weekly GPU quota** reset on Friday 13 November at 23:59. Check what's left before any run.

---

## 2. What we've learned

These are ordered by how much they should steer what we do next.

**1. The time cap probably isn't the lever: P2's 13 didn't repeat** (E9).
- **For:**
  - P2 changed one thing, 7 minutes to 8, and drew 13 against B's 9.
  - A public bundle with the same budget (28 calls, 8 minutes) and an unrelated prompt also drew 0.22.
  - Model generation is 97% of agent time, so the cap limits how much the model can write. One more minute buys about 2,000 output tokens, which is 4 to 6 more steps for a heavy-thinking run.
  - On dev the cap rarely binds: 2 to 4 runs in 30. Renaming the dev repositories doubled the share of runs at the cap, which points to unfamiliar hidden code hitting it more often.
- **Against:**
  - P3, at 9 minutes, drew 8.
  - P2 itself, resubmitted byte for byte, drew 9.
- **Why that matters:**
  - A higher cap changes only the runs that reach the old one, so the ninth minute can't by itself lose tasks that finished sooner.
  - P3 got a score, so it didn't run past the 12-hour limit. Staff say a run past it scores nothing (forum topic 743063).
  - The same bundle drew 13 and then 9, so one draw moves by 4 tasks on its own.
- **Status:** settled as far as the leaderboard can settle it. P2's two draws average 11, and B's one draw is 9. That gap is within the leaderboard's noise.
- 8 minutes stays harmless, but it is not a proven gain. It also leaves less of the 12-hour limit for any change that lengthens runs.

**2. Dev scores don't predict the leaderboard, and our runs barely vary.**
- Dev scores of 9 to 13 out of 30 all became 7 to 9 out of 58.
- A renamed, history-free copy of the dev set scored the same as the original (E6). So name recall isn't the gap, and the disguised set isn't a better proxy.
- Paired runs differ on only 1 to 3 tasks in 30, even between different bundles. One 58-task draw therefore varies by about 1 to 2 tasks.
- The leaderboard varies more than that.
  - P2 drew 13 and then 9 with the same zip.
  - A public bundle resubmitted unchanged fell by 4 (forum topic 757588).
  - Across the paper-track writeups, the same bundle varies with an SD of about 1.7 tasks (`docs/paper-track-writeups-digest.md`, section 1).
  - Our eight draws from working bundles (8, 9, 8, 9, 7, 13, 8, 9) have an SD of 1.8, which fits a single mean of about 9.
- A single difference of 3 or 4 on the leaderboard is only a lead. Telling apart two bundles 2 tasks apart takes about 12 draws each, so the leaderboard can confirm only large gains.

**3. Where we lose doesn't depend on the repository** (E7, 94 unsolved runs).

| Where the patch went | Share of unsolved runs |
| :--- | ---: |
| Some, but not all, of the files the reference fix changes | 39% |
| All of those files, but the tests still fail | 29% |
| No patch | 17% |
| Only files the reference fix doesn't change | 15% |

- **Solve rate by fix size:**

  | Fix size | Solve rate |
  | :--- | ---: |
  | 10 lines or fewer | 70% |
  | 41 to 150 lines | 20% |
  | More than 150 lines | 0% |

- **Big fixes run out of budget before they are complete.**

**4. Extra work per task didn't carry over.**
- D3's toolkit gained 3 tasks on dev and lost 1 on the leaderboard.
- P1's issue check turned into reproduction loops (E3) and drew 7.
- If finding 1 holds, hidden runs don't have the time to finish extra work.

**5. Finding the file isn't the bottleneck on dev** (E1). The coder reached the right file by call 2 in most tasks.

**6. A background job can run alongside the agent** (E4). In both sandboxes, it survives if it leaves the call's process group before the call returns. This keeps idea M2 open.

---

## 3. Plan

### 3.1 Leaderboard slots

There is one slot per UTC day, and an unused slot is lost.

| Date | Slot | Status |
| :--- | :--- | :--- |
| Thu 12 | P3, 9 minutes | Submitted, ref `58263479` |
| Fri 13 | P2 again: P3 drew 8, and the rule for 11 or fewer says resubmit P2 | Submitted, ref `58301699` |
| Sat 14 onwards | One per day | From section 3.2 and E8 |

**How to read P3.** This was written before the result. P2 drew 13, and one draw varies by about 1 to 2 tasks.

| P3's score | What it means | What comes next |
| :--- | :--- | :--- |
| 15 or more | More time keeps paying | Buy time per step, such as with lighter thinking, before trying 10 minutes, because of the 12-hour limit |
| 12 to 14 | No clear gain beyond 8 minutes | P2 stays the base, and new arms stay at 8 minutes |
| 11 or fewer | Doubt on P2's 13 | Resubmit P2 unchanged |
| No score, or a timeout error | The 9-minute run broke the 12-hour limit | 8 minutes is our ceiling. P2's run came within about 25 minutes of the limit, so nothing added to P2 can make runs longer |

**P3 drew 8.** By the rule above, that casts doubt on P2's 13, and P2 is resubmitted unchanged.

**How to read P2's second draw.** This was written before the result. The two draws will be compared with B's 9 and our 7-minute range of 7 to 9.

| P2's second draw | What it means | What comes next |
| :--- | :--- | :--- |
| 12 or more | The 8-minute gain is real. P3's 8 then points to the stated 9 minutes changing the model's pacing, or to bad luck | Stay at 8 minutes. C8 with the output guard and L8 compete on top of P2 |
| 10 or 11 | P2 is likely a little better than B, by about 1 to 3 tasks. Luck inflated the 13 | P2 stays the base. Ideas are judged on more than one draw |
| 9 or fewer | The 13 was luck, and time isn't the lever | The lineage sits at 8 to 9, and we need a different kind of idea. P2's 13 still stands on the public board |

**P2's second draw was 9,** so the third row applies.
- The 13 was luck, and time isn't the lever.
- The lineage sits at 8 to 9, and we need a different kind of idea.
- P2's 13 still stands on the public board.

Experiment 04 picks this up.

**Friday's slot, chosen by P3's score.** P3 came in at 8, so the third row applies.

P2 took about a day to score, so P3's score may land before Friday's slot closes at 23:59 UTC. The plan is to build the candidates now and pick one when the score arrives:

| P3's score | Friday | Why |
| :--- | :--- | :--- |
| 15 or more | **T1, lighter thinking** | Time pays, so make each step cheaper |
| 12 to 14 | **C8 or L8** (C or L on 8 minutes) | Time stops being the limit at 8 minutes, so try for quality |
| 11 or fewer | **P2 again** | Check whether its 13 holds |
| No score | **T1** | 8 minutes is the ceiling. T1 shortens runs, while C8 and L8 lengthen them |
| Not back in time | **T1** | It fits every reading except P2 having been luck |

### 3.2 GPU runs

Each run starts only after you confirm the remaining quota, and runs go one at a time. Two runs at once each use quota, and a run cut off by the quota saves nothing.

**Before the reset.** 2 h 13 min of the 30 h were left on 2026-11-12, and the quota resets about 40 hours later. C8's 6-task test ran alone and took about 34 minutes (E10), which leaves about 1 h 35 min. T1 needs no test: it changes one setting and can't break the bundle's structure.

**After the reset: E8, rebased on 8 minutes.**
- P2 is the baseline on the 37 large-fix tasks, followed by C8 and L8. They run one at a time, about 3.5 hours each.
- The rule written before any result (appendix E8) still applies.
- Each arm gets one more check: its mean agent time and share of runs at the cap, against P2's.
- OOD-45 is only for the finalists.

### 3.3 Final selection

The private score is the better of our two final submissions (forum topic 752220). So pick two strong bundles that fail on different tasks. P2, or whatever beats it, is one of them.

---

## 4. Ideas

### 4.1 Dark-horse ideas, updated for P2's result

A dark horse here is an idea that:
- our bundle lineage has never tried;
- has a mechanism rooted in our runs;
- could move 3 or more hidden tasks;
- doesn't depend on the repository.

The 2026-11-11 version recommended Sprint (DH1) for Thursday and the explorer-then-coder design (DH2) for Friday. P2's result changes that. Time is the one lever with leaderboard evidence, so each idea is now judged by its time cost per task as well as by its target.

| Idea | What it is | What P2's result changes | Now |
| :--- | :--- | :--- | :--- |
| **T1, lighter thinking** (new) | P2 with `thinking_budget` 1024 instead of 2048 | It goes at the same constraint from the cost side: cheaper steps, so more of them fit in 8 minutes | **Friday candidate** |
| DH1, Sprint | Built on L: temperature 1.0, 44 calls, 6 minutes, terse thinking | Its cut to 6 minutes goes against the only leaderboard result, and 44 calls lengthen runs | **Dropped as designed.** Terse thinking lives on in T1, and the temperature change in DH4 |
| DH2, explorer then coder | An explorer writes a brief; the coder starts with a clean context holding only the issue and the brief | It adds a model call and a handoff, and both cost time | **Lower.** Only after a shakedown that measures its time |
| DH3, minimal prompt | B's settings with about 10 lines of prompt | A shorter prompt means fewer tokens on every call, and fewer rules to think about | **Higher.** It may save time as well as test our scaffolding |
| DH4, sampling alone | B with temperature 1.0 and `top_k` 64 | Its effect on thinking length is unknown | Unchanged: low |
| DH5, reviewer | A reviewer with no tools checks the diff against the issue before submitting | It adds a model call | **Lower** |
| DH6, patch by call 4 | The edit deadline moves from call 10 to call 4 | An earlier first edit leaves more of the clock for finishing | Unchanged: medium |
| DH7, parallel explorers | Two read-only explorers run at once | Exploration isn't our bottleneck | Not recommended |

**T1, lighter thinking.**
- **Why.**
  - The runs that hit the cap averaged 394 to 1,126 output tokens per call, against about 130 to 330 for the rest.
  - Most calls use well under 1,024 tokens, so the new limit trims only the longest thinking steps. Those are the steps that use up the clock in capped runs.
  - A terse-thinking line in the prompt is a possible second version.
- **Against.**
  - Those long thinking steps may be where hard problems get solved.
  - The public 0.22 bundle thinks more, with a budget of 4,096, and also drew 13.
- **Risk:** medium. **Build:** 5 minutes, as a single change from P2.

**DH2, explorer then coder.** It is a `SequentialAgent`:
- the explorer has read-only tools and about 8 calls, and writes a brief to `output_key: brief`;
- the coder has `include_contents: none`, so it starts with no history, and gets `{problem_description}` and `{brief}`.

The aim is to keep the coder's context small through long multi-file changes. Our only multi-agent bundle, D, drew 0.08 because of a defect, so this needs a shakedown before any slot.

**DH3, minimal prompt.**
- **What stays:**
  - the budget;
  - heredoc edits;
  - an edit by call 10;
  - the issue's names used exactly;
  - submitting at the end.
- **Against.** Some rules have measured value. The heredoc rule cut edit failures from 43% to 11%.

**DH6, patch by call 4.** Two public studies support an earlier first edit:
- runs whose first edit came by call 12 solved 66%, against 24% for those after call 20;
- an edit deadline cut runs with no edit from 38% to 12%.

The risk is that a forced early edit anchors the run on a wrong guess.

**Set aside.**
- **Bigger call budgets at the same cap:** mean time rises toward the 12-hour limit.
- **LoRA:** public attempts reached at most 0.06.
- **A second, smaller model for exploration:** it is unclear whether the scorer serves two models on 4 L4s.

### 4.2 Every idea and its status

**Submitted:**

| Idea | Bundle | Result |
| :--- | :--- | :--- |
| Pacing settings | B | 9 of 58 |
| Checking toolkit | D, then D3 | 5, then 8 |
| An issue check in place of pytest | P1 | 7. Confounded by reproduction loops (E3) |
| 8 minutes | P2 | **13**, then 9 on a byte-for-byte resubmission |
| 9 minutes | P3 | 8 |

**Built, waiting for a gate or a rebuild:**
- C, memory: the pinned issue and the state line (ideas 2 and 5 of the original nine);
- L, change list (from E7);
- P1b, no test suite (dropped from the slots).

**Planned:**
- T1, lighter thinking;
- C8 and L8, which are C and L rebuilt on 8 minutes.

**On hold.** These are mechanisms from the earlier reports. Each needs a GPU shakedown, and each adds work per task, which E9 now counts as a cost.

| Idea | What it is | State |
| :--- | :--- | :--- |
| M1, issue-aware first stage | One call passes the issue's terms to a script. The coder starts with where each term is defined, the related test files and facts about the environment | Not built. E1 shows finding the file is cheap on dev |
| M2, background test oracle | Runs related tests on the original code at time zero, reruns them after edits, and says which failures were there before | G1 passed (E4). Not built |
| M3, rollback at the deadline | Restores the last state that compiles if time runs out mid-edit | Speculative. Needs a rules check |
| Toolkit v2, arm E | `edit.py`, with several checked edits per call and `edit_file` dropped; a coverage-based `check.py`; `locate.py` with precedent commits; a caller list; `repro.py`; a clock line in every output | Proposed on D3 and not built, because D3's toolkit didn't gain on the leaderboard. Its CPU checks are in appendix D.3 |
| TPU run capacity | Gemma 31B on TPU v5e-8 would roughly double our runs per week | Not tried |

**Dropped:**

| Idea | Why |
| :--- | :--- |
| 36 calls (D3) | It didn't reduce call-cap stops, and it lengthens runs |
| More prompt rules | The model ignores them: an edit by call 10, `get_status` at fixed calls |
| Graph tools | No gain in any published test (47% with them, 50% without) |
| LoRA for the main track | No published adapter beats its base, and adapters slow every call |
| Sub-agents for locating | They share the coder's budget, and two-agent designs scored worse in public runs |
| `twins.py`, files that change together | It found 3 of 62 reference files |
| The disguised set as a gate | It tracks the original dev set, not the leaderboard (E6) |
| A 6-minute cap | It goes against P2 |

---

## Appendix

### A. Bundles

`python3 build_bundles.py` checks each prompt against our rules and prints these hashes.

| Arm | Hash | Folder | What it is |
| :--- | :--- | :--- | :--- |
| B, base | `8cd4cd278390` | `bundles/b-pace/submission/` | Experiment 02's arm B, unchanged. Dev 10 of 30; public 9 of 58 |
| P1, issue check | `dac84181a741` | `bundles/p1-issue-check/submission/` | B with one prompt bullet replaced: check the fix with asserts taken from the issue, run before and after the edit, and leave pytest and the existing tests unrun |
| P2, 8 minutes | `d630add91fc9` | `bundles/p2-eight-minutes/submission/` | B with `max_time_minutes` 8 and the prompt's budget line to match |
| P3, 9 minutes | `c8b18a6b59d8` | `bundles/p3-nine-minutes/submission/` | B with `max_time_minutes` 9 and the prompt's budget line to match |
| P1b, no test suite | `c352a85609f0` | `bundles/p1b-no-tests/submission/` | B without the pytest step: after the first edit, it checks only that the package imports |
| C, memory | `8caf59e5ca21` | `bundles/c-memory/submission/` | B plus a state line at the start of every thinking step, and the issue pinned at the end of the prompt with `{problem_description}` |
| C8, memory on 8 minutes | `438fc4be6b8b` | `bundles/c8-memory/submission/` | C with `max_time_minutes` 8 and the prompt's budget line to match. Equivalently, P2 plus C's two prompt changes |
| L, change list | `45f9fd6cf468` | `bundles/l-change-list/submission/` | B plus a change list in the thinking before the first edit (twins, aliases, other constructors, re-exports), one search for the changed names once the listed edits are done, and whole-function heredoc edits. The finish step checks the diff against the list |
| D3, toolkit | `8ab357e5b9ee` | `bundles/d3-toolkit/submission/` | Experiment 02's D3, unchanged, for the calibration. Dev 13 of 30; public 8 of 58 |

Each arm apart from B and D3 is byte for byte B outside the change described.

**Full hashes:**

| Arm | SHA-256 |
| :--- | :--- |
| B | `8cd4cd2783904f4cfbaf0985813b8cf00592065352c66d78a3db1c2bca884426` |
| P1 | `dac84181a741e156b8ed15d91591ddc9799e9f053a53095caaef520916f81597` |
| P2 | `d630add91fc9a5624e402762f51dd7bdc642c8157840656242dedf08e265d12c` |
| P3 | `c8b18a6b59d8efbe09e471b400e4efdf6444ab521727359269c8afb6d9a96b6f` |
| P1b | `c352a85609f0d1737d2ba26f2c36d4a4c5d9688315a6772f7b8caff0bdf3d367` |
| C | `8caf59e5ca212b10e5b8b8b402a9ff8b124a1205ad0fa58257f987e5694606b0` |
| C8 | `438fc4be6b8b7bd5702f29e31b619e3b820a6b5b77ca8664380abd773b25fd7c` |
| L | `45f9fd6cf46868070b993b3974c626dbbb4bdc7d3614c4851619b2de411ac6ab` |
| D3 | `8ab357e5b9ee9b0d763d017b98e83a28259ab57d2452ae6bc7797cf7361e8470` |

**How a submission is made:**
1. `python3 make_submit_notebook.py ARM` writes `submit-ARM.ipynb`. The notebook writes every bundle file, checks the result against the submission rules, builds a deterministic zip, and refuses to finish unless the zip's SHA-256 matches the hash above.
2. Run the cells locally first, using `uv run --with pyyaml`.
3. `sh kaggle/push.sh submit ARM` pushes the notebook. It runs on CPU and uses no GPU quota.
4. Check the output's hash, then run `kaggle competitions submit gemma-4-developer-agent -k bomera/experiment-03-submit-ARM -v N -f submission.zip -m DESCRIPTION`.

**Run notebooks:**
- `python3 make_run_notebook.py ARM TASK_LIST` writes `run-ARM.ipynb`. It has modes for disguised, OOD-45 and large-fix lists.
- `sh kaggle/push.sh check ARM` runs check mode on CPU. It grades the no-op and reference patches, with no model.
- `sh kaggle/push.sh run ARM` runs the agent on L4×4.

### B. Submission records

| Arm | Submitted | Ref | Notebook | Hash check | Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| P1 | 2026-11-10 12:19 UTC | `58200528` | [`experiment-03-submit-p1-issue-check`](https://www.kaggle.com/code/bomera/experiment-03-submit-p1-issue-check) v1 | Local, committed and Kaggle all `dac84181a741…` | 0.12 (7 of 58), seen 11-11 |
| P2 | 2026-11-11 04:26 UTC | `58224845` | [`experiment-03-submit-p2-eight-minutes`](https://www.kaggle.com/code/bomera/experiment-03-submit-p2-eight-minutes) v1 | Committed and Kaggle `d630add91fc9…` | 0.22 (13 of 58), seen 11-12 |
| P3 | 2026-11-12 06:18 UTC | `58263479` | [`experiment-03-submit-p3-nine-minutes`](https://www.kaggle.com/code/bomera/experiment-03-submit-p3-nine-minutes) v1 | Local and Kaggle `c8b18a6b59d8…` | 0.13 (8 of 58), seen 11-13 |
| P2, draw 2 | 2026-11-13 08:09 UTC | `58301699` | [`experiment-03-submit-p2-eight-minutes`](https://www.kaggle.com/code/bomera/experiment-03-submit-p2-eight-minutes) v1, the same output as draw 1 | Kaggle output re-downloaded, `d630add91fc9…` | 0.15 (9 of 58), seen 11-14 |

Earlier submissions came from experiments 01 and 02. Their refs are listed with the experiment that made each one:

| Submission | Ref |
| :--- | :--- |
| Experiment 01, draw 1 | `58027012` |
| Experiment 01, draw 2 | `58054210` |
| D | `58086478` |
| D3 | `58119521` |
| B | `58153717` |

**Readings written before each result:**
- **P1:**
  - clearly above 9 would mean running existing tests costs us on the hidden repositories;
  - clearly below would mean tests help even there;
  - 8 or 9 would be ambiguous.

  It drew 7, but E3 showed a confound: the issue check cost solves through reproduction loops. A gap of 2 is also within noise. So P1 doesn't settle the question about tests.
- **P2:** above 9 would mean the 7-minute cap costs tasks on the hidden set; 8 or 9 would mean it doesn't. It drew 13 (E9).
- **P3:** 15 or more, more time pays; 12 to 14, no gain beyond 8; 11 or fewer, doubt on P2's 13; no score, the 12-hour limit (section 3.1). It drew 8, which is the third case.
- **P2, draw 2:** 12 or more, the 8-minute gain is real; 10 or 11, P2 is a little better than B; 9 or fewer, the 13 was luck and time isn't the lever (section 3.1). It drew 9, which is the third case.

**Timing projection.** Experiment 01's formula for 120 tasks is (start-up + Σ min(agent seconds, cap) × 120 / n + 30 × 120) / 3600 hours.
- B projected 8.86 h at 7 minutes.
- The scorer's 12-hour limit allows a mean of about 327 s per task. That is 12 h, less 1 h of grading and about 0.1 h of start-up, divided over 120 tasks.

### C. Experiment records

#### E1. How fast the coder reaches the file the fix changes (D3's dev run)

`tools/mem_meter.py` was run on D3's 30-task run (`bomera/experiment-02-arm-d3-toolkit` v1), not counting the installer call. A file counts as reached when a call names it.
- The coder reached a file the reference patch changes in 29 of 30 tasks, at call 2 in the median case. It got there at call 1 in 6 tasks, and by call 3 in 22.
- The issue names that file in only 3 tasks.
- 11 of D3's 17 failures had reached the right file by call 2. Finding the file isn't where D3 loses on dev.

#### E2. Disguised-set prototype on three rich tasks

`tools/disguise.py` renames the project everywhere (`rich` → `tessel`, `Textualize` → `Acmeware`, and the author's name), line by line, so every hunk stays valid. It also:
- removes 133 identifying files;
- squashes the history to one commit;
- sets the repo to `acmeware/tessel`.

`tools/validate_disguise.py` checks that the disguised copy grades like the original. All 3 tasks (tessel_3052, 3180 and 3777) matched. One rule was needed: rich's SVG export hashes the title Rich into its element ids, so two strings keep the original name.

#### E3. P1 on six dev tasks: is the rule obeyed, and what does it cost?

`bomera/experiment-03-arm-p1-issue-check` v1 ran on L4×4 with `dev-set-p1-shakedown-6.txt`: six tasks where B ran pytest, of which B solved 3. The agent averaged 264 s per task, for a projection of 9.92 h.

| Task | P1 | B | pytest runs, P1 / B | First edit, P1 / B |
| :--- | :--- | :--- | :--- | :--- |
| fastapi_15030 | No | No | 0 / 3 | call 4 / call 9 |
| fastapi_9555 | **No** | Yes | 0 / 2 | call 19 / call 9 |
| rich_3535 | No | No | 0 / 1 | call 8 / call 12 |
| rich_3052 | No | No | 1 / 1 | call 9 / call 4 |
| requests_7205 | Yes | Yes | 0 / 1 | call 3 / call 8 |
| httpx_3672 | **No** | Yes | 0 / 1 | call 20 / call 16 |

- The pytest ban was obeyed.
- The issue check turned into reproduction loops. In two tasks it pushed the first edit past call 19.
- P1 solved 1 of 6 against B's 3. It lost two tasks that all five earlier 30-task runs had solved.

#### E4. Can a `run_command` call leave a job running in the background? (G1 for M2)

`tools/bg_job_check.py` tests exact copies of swegemma 0.2.11's two command runners:
- **Docker:** `timeout -k 5s T /bin/bash -c CMD` in `python:3.13-slim`, with no network, 4 GB and 2 CPUs. This is the default and very likely the scorer's.
- **subprocess:** our Kaggle runs. It uses `start_new_session=True` and kills the process group after every call.

| How the job is started | Docker: survives? | subprocess: survives? |
| :--- | :--- | :--- |
| `&` or `nohup`, output redirected | Yes | **No** |
| `setsid`, then the call returns at once | Yes | **No** |
| `setsid`, then a wait for the job's pid file | Yes (0.08 s) | Yes (0.05 s) |
| `subprocess.Popen` with `start_new_session=True` | Yes (0.06 s) | Yes (0.03 s) |
| A plain job when the call times out | No | No |

G1 passes on one condition: the job must leave the call's process group before the call returns. Two launches do that reliably. A launch that works under Docker can silently fail in our dev runs, so M2 must use one of the reliable launches.

M2 must also:
- share the container's 2 CPUs;
- keep its logs out of `/workspace`;
- run its baseline on a copy of the base commit, not on the live workspace.

#### E5. The disguised, messy dev set: all 30 dev tasks

To rebuild:

```
python3 -I tools/disguise_all.py dev-set-30.txt SNAPSHOTS_DIR ../../data/tasks.jsonl disguised dev-set-disguised-30.txt --mess
python3 -I tools/validate_all.py SNAPSHOTS_DIR ../../data/tasks.jsonl disguised dev-set-30.txt OUT.jsonl
```

| Original | Alias repo | Tasks |
| :--- | :--- | ---: |
| fastapi/fastapi | northwind/quickserve | 16 |
| Textualize/rich | acmeware/tessel | 11 |
| psf/requests | harbor/fetchkit | 2 |
| encode/httpx | meridian/netio | 1 |

**What each task gets:**
- the project's names replaced everywhere;
- READMEs, docs, changelogs, the licence and CI config removed;
- the history squashed to one commit.

With `--mess`, it also gets three planted test modules that no graded test touches:
- one fails at import;
- one needs the network;
- one takes 40 s.

**Checks, all 30 of 30:**
- no original name is left;
- `git fsck` is clean. Git's automatic gc had raced the tarball once, so it is now off;
- every graded test has the same outcome as in the original, in a `python:3.13-slim` container capped at the wheelhouse's versions (`tools/scorer-constraints.txt`);
- the Kaggle check mode resolved 0 of 30 tasks with the no-op patch and 30 of 30 with the reference patch (`disguised/kaggle-check.txt`).

The snapshots, 61 MB, are not in git.

#### E6. Calibration: B and D3 on the disguised set

B ran as `bomera/experiment-03-arm-b-pace-disguised` v3, and D3 as `bomera/experiment-03-arm-d3-toolkit-disguised` v1. The rule was written before the result: if both stay at 9 or more, renaming and planted tests don't explain the gap.

| Task | B original | B disguised | D3 original | D3 disguised |
| :--- | :--- | :--- | :--- | :--- |
| fastapi_9425 | No | **Yes** | Yes | Yes |
| rich_3782 | No | No | Yes | **No** |
| rich_3676 | No | No | Yes | **No** |
| rich_3067 | Yes | **No** | Yes | Yes |
| **Total of 30** | **10** | **10** | **13** | **11** |

- Both arms kept their dev level, so name recall isn't the gap to the leaderboard.
- The planted tests were barely met. B met the collection error in 3 tasks and D3 in 1, so the broken-environment idea stays untested.
- **Timing:**

  | Arm | Mean agent time | Runs at the 7-minute cap | Runs at the call cap |
  | :--- | ---: | ---: | ---: |
  | B | 245 s | 4 | 13 |
  | D3 | 265 s | 4 | 14 |

#### E7. Why tasks fail: 94 unsolved task runs, classified

`tools/failure_taxonomy.py` classified the unsolved runs from five 30-task runs: D, D2, D3, B disguised and D3 disguised. That is 150 runs, 56 of them solved. The rows are in `runs/taxonomy/unsolved-150.csv`.

**How the tests failed:**

| Kind of failure | Runs |
| :--- | ---: |
| Behaviour | 43 |
| Interface | 31 |
| Broken code | 4 |

**What ended the run:**

| How the run ended | Runs |
| :--- | ---: |
| Submitted | 40 |
| Call cap | 38 |
| Time cap | 16 |

**Solve rate by fix size:**

| Reference fix | Solved |
| :--- | :--- |
| 1 source file | 48 of 85 (56%) |
| 2 source files | 3 of 40 (8%) |
| 3 or more source files | 5 of 25 (20%) |
| 10 changed lines or fewer | 42 of 60 (70%) |
| 11 to 40 lines | 9 of 35 (26%) |
| 41 to 150 lines | 5 of 25 (20%) |
| More than 150 lines | 0 of 30 (0%) |

**Large fixes.** Of the 50 unsolved runs on fixes over 40 lines, 33 ended at a cap and 28 had changed only some of the files.

**Fix sizes by set:**

| Set | Median changed lines |
| :--- | ---: |
| Public 129 | 12 |
| Dev-30 | 26 |
| OOD-45 | 6 |

OOD-45 is mostly small fixes, so it checks that a change doesn't hurt small fixes. It can't measure the losses on large ones.

#### E8. The large-fix set (waiting for the quota)

**The set.**
- `dev-set-large-48.txt` lists the 48 public tasks outside dev-30 whose fix changes more than 10 lines.
- The CPU check (`bomera/experiment-03-arm-b-pace-large` v1) left 37 sound tasks, listed in `dev-set-large-37.txt`: 21 fastapi, 14 rich and 2 requests, 15 of them over 40 lines.
- 11 tasks were dropped for environment reasons:
  - fastapi_14851 and 14077 resolve without a fix;
  - rich_4070, 3130 and 3064 hit newer Pygments colours;
  - fastapi_15785, 15763 and 15745 have no async test plugin;
  - fastapi_14186 and rich_3486 have a required test that never runs;
  - requests_6757 has an expired certificate.

**OOD-45 is ready.** In check mode (`bomera/experiment-03-arm-b-pace-ood45` v1) it resolved 0 of 44 tasks with the no-op patch and 44 of 44 with the reference patch.

**Runs.** On 2026-11-11, B (v2) and C (v1) started together and were cancelled at about 10:40 to fit the quota. Two sessions at once each use quota.

**How to read E8.** This was written before any result. Comparisons are paired, on the same 37 tasks against the baseline, now P2.
- **Promote** a candidate to OOD-45 if it wins by 3 or more tasks net and its mechanism shows:
  - **L:** fewer patches that cover only some of the reference fix's files, and no rise in call-cap stops;
  - **C:** fewer interface failures, and no more than 1.5 times the baseline's compactions per task.
- **Drop** it if the net difference is 0 or less, or if the mechanism doesn't show.
- **Rerun on dev-30** if it wins by 1 or 2.
- **Before a slot,** it must not lose to the baseline on OOD-45 by more than 2 tasks net.

#### E9. Why P2 drew 13 of 58

**Is it luck? Probably not.**
- Paired dev runs differ on 1 to 3 tasks in 30 (`tools/paired_noise.py`):

  | Pair | Tasks that differ |
  | :--- | ---: |
  | D3 against D3 disguised | 2 |
  | B disguised against D3 disguised | 1 |
  | D2 against D3 | 3 |
  | D against D2 | 4 |

- On 58 tasks, one draw therefore varies by about 1 to 2 tasks. Our five 7-minute draws span 7 to 9.
- A gap of 4 from luck alone has a chance of roughly 1 in 10 to 1 in 150.
- **A caution.** A public 0.24 bundle, resubmitted unchanged, drew 0.17 (forum topic 757588). That mixes noise with the selection of best published draws.
- **Support.** The public 0.22 bundle with four config files uses 28 calls, 8 minutes and temperature 0.2. Its prompt is different, and its thinking budget is 4,096.

**Where the minutes go** (`tools/time_split.py`, B's disguised run).
- Model generation took 7,023 s of 7,244, or 97%. Commands take seconds.
- Capped runs took 12 to 33 s per call (394 to 1,126 tokens), against 4 to 10 s for the rest.
- Output runs at about 30 to 35 tokens per second.

**Why dev didn't predict it.**
- On dev:
  - B hit the cap in 2 of 30 original tasks and 4 of 30 disguised ones;
  - no solved run ended after 325 s;
  - the capped runs were far from a fix.
- Renaming lengthened runs, though:
  - B went from 233 to 245 s, and D3 from 257 to 265 s;
  - both doubled their share at the cap, from 7% to 13%.

  Less familiar code means more thinking per step.

**What we can't tell.** Kaggle reports only the total and records no finishing time, so the hidden runs' timing can't be measured.

**Update, 2026-11-13: P3, at 9 minutes, drew 8.**
- A higher cap changes only the runs that reach the old one, so the drop can't come from the extra minute alone.
- P3 was scored, so it finished inside the 12 hours.
- What is left is luck, or pacing set by the stated budget.
- By our dev-based noise figures, a gap of 5 between P2 and P3 is unlikely. So either the leaderboard varies more than dev runs do, or the stated budget matters.
- The 1-in-10 to 1-in-150 estimate above rested on dev noise. It is likely too confident.

**Update, 2026-11-14: P2's second draw, byte for byte, drew 9.**
- The same zip drew 13 and then 9. The leaderboard's noise, not the extra minute, explains most of the 13.
- With an SD of about 1.7 to 1.8 tasks per draw, the 13 sits about 2 SD above our mean of 9. That is what you'd expect as the best of eight draws.
- The answer to "is it luck?" above is now: mostly yes.

#### E10. C8's first GPU run: 6 disguised tasks

The run is `bomera/experiment-03-arm-c8-memory-disguised` v1, on L4×4, pushed on 2026-11-12 as the only GPU session. It uses `dev-set-disguised-shakedown-6.txt`: the disguised copies of the six tasks E3 used.

| Task | Original |
| :--- | :--- |
| quickserve_15030 | fastapi_15030 |
| quickserve_9555 | fastapi_9555 |
| tessel_3535 | rich_3535 |
| tessel_3052 | rich_3052 |
| fetchkit_7205 | requests_7205 |
| netio_3672 | httpx_3672 |

B's disguised run (E6) kept per-call logs for these tasks, so the comparison is like for like. B's numbers on them:
- a mean agent time of 225 s;
- 8.89 s of model time per call;
- a patch in 6 of 6 tasks;
- 3 solved: quickserve_9555, fetchkit_7205 and netio_3672;
- first-call prompts of 2,267 to 3,497 tokens.

**How to read it.** This was written before the result. Six tasks can't measure a solve rate, so the solved count is reported but decides nothing.

| Check | Pass |
| :--- | :--- |
| The issue arrives | Every task's first call has more prompt tokens than B's on the same task, by about the issue's length. The prompt holds the issue text, not the literal `{problem_description}` |
| Nothing breaks | A patch in at least 5 of 6 tasks, and no agent errors other than the time cap |
| Time per step | Model time per call no more than 15% above B's, so 10.2 s or less |
| State line | Reported if the traces show the thinking text; it decides nothing |

What each outcome leads to:
- **Every check passes:** C8 can take a slot, which section 3.1 offers if P3 draws 12 to 14. It joins E8 after the reset.
- **The issue is missing, or something breaks:** fix it before any slot.
- **Only the time check fails:** C8 costs time that the hidden set doesn't have. A lighter version keeps the pinned issue and drops the state line.

**Result.** The run finished in about 34 minutes, with vLLM ready in 355 s. It solved 3 of 6, the same three tasks as B (`runs/c8-memory-disguised/`, `tools/shakedown_compare.py`).

| Task | Solved, C8 / B | Agent s, C8 / B | Model s per call, C8 / B | First prompt tokens, C8 / B | Issue, about tokens |
| :--- | :--- | :--- | :--- | :--- | ---: |
| quickserve_15030 | No / No | 138 / 173 | 6.1 / 8.6 | 2,782 / 2,664 (+118) | 37 |
| quickserve_9555 | Yes / Yes | 205 / 253 | 7.5 / 8.6 | 4,435 / 3,497 (+938) | 738 |
| tessel_3535 | No / No | 256 / 231 | 14.9 / 11.5 | 2,783 / 2,664 (+119) | 48 |
| tessel_3052 | No / No | 200 / 192 | 9.1 / 9.1 | 3,237 / 2,891 (+346) | 215 |
| fetchkit_7205 | Yes / Yes | 313 / 218 | 17.3 / 6.1 | 2,522 / 2,297 (+225) | 152 |
| netio_3672 | Yes / Yes | 361 / 286 | 11.2 / 8.9 | 2,411 / 2,267 (+144) | 60 |
| **All six** | **3 / 3** | **245 / 225** | **10.59 / 8.89** | | |

- **The issue arrives: pass.** On every task, the first prompt grows by about 80 tokens plus the issue's length: 118 tokens for a 37-token issue, 938 for a 738-token one. A placeholder left unfilled would add the same amount everywhere. The literal `{problem_description}` in the traces is the stored instruction template, not what the model saw.
- **Nothing breaks: pass.** All 6 tasks made a patch. There were no agent errors, and no run hit the 8-minute cap.
- **Time per step: fails as written,** at 10.59 s against the 10.2-s bar, or 19% above B.
  - All of the excess is one call. In fetchkit_7205, after `submit_patch`, the model's closing message ran to the 8,192-token output limit in 231 s. It repeated "Wait, I'll just do one more `run_command` to see the diff." and "Actually, I'll just finish." about 256 times each.
  - The task was already solved and its patch submitted, so the loop cost time, not the task.
  - Without that call, C8 took 8.97 s and 298 output tokens per call, against B's 8.89 s and 294, about 1% more.
  - Thinking per call is the same: 618 characters against B's 620.
- **State line: not checkable.** Our logs keep the length of the thinking, not its text.

**Runaway calls in other runs.** Earlier runs had none:

| Run | Model calls | Calls that ran to the output limit |
| :--- | ---: | ---: |
| B, disguised | 828 | 0 |
| D3, disguised | 927 | 0 |
| P1's six tasks | 138 | 0 |
| C8 | 137 | 1 |

One event can't show whether C8 causes it.
- **On the scorer,** a runaway costs up to about 4 minutes of the 12-hour budget each time it happens.
- **After a patch is submitted,** it costs no task.
- **Before a submission,** the 8-minute cap would cut it short, along with the edits the run hadn't made yet.

**What this means.**
- **As written, the rule sends C8 to the lighter version, without the state line.** But the evidence doesn't support that fallback's premise: neither of C's changes made each step slower.
- **The open risk is the runaway.** `max_output_tokens` 4,096 instead of 8,192 would halve its cost. Our largest normal call wrote 2,121 tokens. That guard would be a further change to the bundle, and it would suit any bundle, P2 included.
- **C8 doesn't take a slot until you decide.** The choice is between C8 as it stands, C8 with the 4,096 guard, or neither.

### D. Background

#### D.1 Experiment 02's end, and D3's 17 failures

| Arm | Hash | Dev, of 30 | Projected hours |
| :--- | :--- | ---: | ---: |
| Experiment 01 | `1b0385d9c574` | 9 | 10.01 |
| B, pacing | `8cd4cd278390` | 10 | 8.86 |
| D, toolkit | `cc52663a69d9` | 12 | 9.96 |
| D2, command-format fix | `b99fa8abdac9` | 10 | 8.56 |
| D3, 36 calls | `8ab357e5b9ee` | 13 | 9.69 |

D3's 17 failures, labelled from its traces:

| Label | Tasks |
| :--- | ---: |
| Can't be solved from the issue text | 7 |
| Incomplete fix or convention miss | 4 |
| A regression its checks never tested | 3 |
| Exploration, wrong location or budget | 3 |

**Regressions.** 8 of 9 regressions across the five runs were in test files that `check.py` never ran, because it chose tests by file name. fastapi_14448 broke `tests/test_dependency_wrapped.py` in all five runs.

**Swing tasks.** Across the five runs:
- 8 dev tasks were always solved;
- 16 were never solved;
- every difference between arms came from the remaining 6.

#### D.2 Two public bundles compared (read, not run)

| | B | Public, drew 0.22 | Public, budget-aware v2 |
| :--- | :--- | :--- | :--- |
| Calls, command timeout | 28, 240 s | 28, 240 s | 28, 240 s |
| Minutes | 7 | **8** | **8** |
| Thinking budget | 2,048 | 4,096 | 4,096 |
| Prompt focus | Pacing; run the module's test file | Messy repositories: what not to do with tests and the environment | The issue as the specification; batched searches |

#### D.3 CPU checks for the toolkit ideas (2026-11-07)

- **Coverage-based test choice.** On rich_3180, 29 tests run `chop_cells` without naming it, and 12 of them fail on D3's patch. D3's `check.py` had passed it.
- **Splitting a name that doesn't exist yet.** On rich_3777, splitting `TTY_INTERACTIVE` and searching for `interactive` finds the line the reference fix edits.
- **Git history.** `git log -S TTY_COMPATIBLE` returns two commits that touch exactly the files the reference fix changes.
- **Callers.** On rich_3052, the one caller of `check_choice` is the function D3 missed.

#### D.4 Harness facts the designs rely on

- The scorer runs Python 3.13 in Docker. Our Kaggle runs use 3.12 with subprocess sandboxes.
- `problem_description` is in session state, so an instruction can include `{problem_description}`. Scripts can't see the issue unless the model passes it.
- `max_tool_calls` counts every agent's calls together. `get_status` and `submit_patch` are free.
- Compaction triggers at 14,336 tokens. It keeps only the model's text and thinking, and drops tool results.
- The patch survives both the call cap and the time cap. The working tree is graded as it stands.
- The context window is 32,768 tokens.
- A malformed `run_skill_script` arguments array can hang the server (forum topic 753973).

#### D.5 Tools

| Tool | What it does |
| :--- | :--- |
| `tools/mem_meter.py` | How fast the coder reaches the file the fix changes (E1) |
| `tools/disguise.py`, `tools/disguise_all.py` | Build the disguised set (E2, E5) |
| `tools/validate_disguise.py`, `tools/validate_all.py` | Check that disguised tasks grade like the originals (E2, E5) |
| `tools/scorer-constraints.txt` | Version caps from the wheelhouse, for validation |
| `tools/p1_compliance.py` | Count P1's pytest runs and issue checks (E3) |
| `tools/bg_job_check.py` | Background jobs under both sandboxes (E4) |
| `tools/failure_taxonomy.py` | Classify unsolved runs (E7) |
| `tools/time_split.py` | Split agent time into model time and tool time (E9) |
| `tools/paired_noise.py` | Run-to-run noise from paired runs (E9) |
| `tools/shakedown_compare.py` | Compare a six-task run with B on the same tasks: issue arrival, breakage, time per call (E10) |
