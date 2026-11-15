# Forum and Leaderboard Scan, 2026-11-15

**Read on:** 2026-11-15, 11:00 to 11:40 UTC. **Covers:** the main competition's forum topics and public notebooks since 2026-11-05, and the leaderboard as of 11:14 UTC.

This continues two earlier digests. [promising-ideas-and-things-not-to-try.md](promising-ideas-and-things-not-to-try.md) covers the forum and notebooks up to 2026-11-05. [paper-track-writeups-digest.md](paper-track-writeups-digest.md) covers the paper track's 1,488 writeups. Numbers like (758547) are forum topic ids. Each one's title is in the [sources table](#sources). Results are as their authors report them.

---

## 1. Summary

- **No top team has published its method.** Rank 1 (Yurnero, 0.29) has posted nothing and hasn't submitted since 29 October.
- **The 0.24 block is part luck and part better configs.**
  - Luck: teams' best scores rise with how often they submit.
  - Configs: a careful census of public configs (notebook `dariushafshar/gemma-4-most-run-public-config-averages-10-58`) finds that repeat draws explain only part of the gap between the 0.17 and 0.24 blocks.
- **Our line may sit a little below the most-run public config.**
  - The census puts Budget-Fit V5 at 10.0 of 58 over 10 draws.
  - Our nine draws average 8.7.
  - The gap is 1.3 tasks, 1.9 standard errors: suggestive, not proven.
- **More calls don't help on our swing set.** K36 (P2 with 36 calls instead of 28) solved 14 of 19, the same as P2, and passed the time check. It is dropped (section 4.2).
- **One new lead touches our own history: D3's toolkit may never have run on the scorer.** A bundle that relies on skill scripts scores 0.00 on the scorer but works locally (758547). D3 installed its toolkit with a skill script. Section 4.1 has a one-slot probe that would settle it.
- **A deadline to plan around.** Kaggle's metadata lists a notebook publishing deadline of 25 November (759388). It is not yet clear whether that blocks new private notebook versions. Our submissions are made from notebook versions, so the safe course is to push the submit notebook of every bundle we might submit before 24 November.
- **The small-model prize is still thin at the top.** On the host's small-model board, 2 teams hold 0.12 (7 of 58) and 21 hold 0.10, out of 1,035. We have never entered it.

---

## 2. The leaderboard

5,786 teams at 11:14 UTC.

| Score | Tasks of 58 | Teams | Median submissions | Teams on 2026-11-10 (757588) |
| :--- | ---: | ---: | ---: | ---: |
| 0.29 | 17 | 1 | 18 | 1 |
| 0.24 | 14 | 14 | 27 | 11 |
| 0.22 | 13 | 98 | 20 | 74 |
| 0.20 | 12 | 501 | 16 | 416 |
| 0.18 | 11 | 1,070 | 11 | |
| 0.17 | 10 | 1,061 | 7 | 964 |
| 0.15 | 9 | 829 | 4 | 764 |
| 0.13 | 8 | 488 | 3 | |

**We are rank 96, at 0.22 with 11 submissions.** Three teams have reached 0.24 since 10 November.

**How to read it:**
- **The board shows each team's best draw.** The same files vary by about 1.6 tasks per draw.
  - Under a normal model, the best of 10 draws sits about 2.4 tasks above the config's mean, and the best of 20 about 2.9 above it.
  - The median submission count rises with every step up the board, as best-of-n predicts.
- **Luck is not the whole story, though.** The census works out that going from 7 to 16 draws should add only about 0.65 tasks, while the 0.17 and 0.24 blocks are 4 tasks apart. The rest comes from better configs and more effort.
- **The 0.29 doesn't fit the pattern.** 14 teams sit at 14 tasks and none at 15 or 16. If the board's top were pure noise from configs averaging 10 to 12, some teams would reach 15 before anyone reached 17. So Yurnero's 17 is more likely a genuinely different setup, or a one-off from the scorer, than ordinary luck. We can't tell which from outside. Either way, its private score comes from the other half of the tasks.

**What a public config scores when rerun** (all author-reported):

| Config | Draws, in tasks of 58 | Mean | Source |
| :--- | :--- | ---: | :--- |
| Budget-Fit V5, most-run public config | 10 draws | 10.0 | census notebook |
| Budget-Aware v2, version 10 | First run 13, then 7, 7, 8, 9, 10, 10, 10 | 8.7 after the first | census notebook |
| Budget-Fit v6 prompt-only, claimed 0.24 | 10 | | 757588 |
| Budget-Fit, 4 minutes per task | 10, then 7 for byte-identical files | | 758969 |
| "Caveman Thinking", Budget-Fit plus terse thinking | 11, 10, 10, 9 | 10.0 | census notebook, update of 2026-11-14 |
| Budget-Fit, the same census author's own draws | 10, 10, 8, 10 | 9.5 | census notebook, update of 2026-11-14 |
| **Our line, nine draws** | 8, 9, 8, 9, 7, 13, 8, 9, 7 | **8.7** | our records |

---

## 3. What the forum added since 2026-11-05

| Finding | Source | What it means for us |
| :--- | :--- | :--- |
| A bundle whose agent works only through a skill script scored 0.00 twice on the scorer. Locally it resolves about 40% of tasks, including in the harness's Docker mode. No staff answer yet; a second team asked the same | 758547 | D3's installer used a skill script. Section 4.1 |
| Skill names that are not lowercase kebab-case stop the agent compiling, and the board shows 0.00, not an error | 758854 | Not an issue for us: D3's skill is named `toolkit` |
| More calls, single draws: Budget-Fit with 40 calls, a fast exit and the issue pinned at the end drew 13; Budget-Aware v2 with 40 calls and 5.5 minutes drew 9; an earlier 30-call cap drew 10 (125691) | notebook `bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training`, 758969 | Nothing separable on the leaderboard. Our K36 test is section 4.2 |
| Thinking budget 4,096 drew 8; 512 drew 9, then 8 for the same zip | 759329 | Matches experiment 03's finding that thinking budget isn't the lever |
| LoRA adapters changed behaviour offline but not the score (0.12 against the base's 0.15 and 0.13). With an adapter loaded, 0 of 109 calls carried thinking text | 758968 | Keeps LoRA dropped |
| The chat template sorts tool arguments alphabetically, so new_string is written before old_string. That causes most edit_file failures. A fix removed the broken calls but didn't raise solves | 758968, 756607 | Our heredoc edit path already avoids edit_file for anything long |
| 14.7% of deliberately broken fixes still pass the tests | 756400 | Our local solve counts are an upper bound on correct fixes, as everyone's are |
| Half the code graph's repositories have no async functions in it; the hosts say no scored task touches one | 758854 | No effect: we don't use the graph tools |
| 27 public fastapi tasks fail in the standard sandbox for missing test packages | 756587, 757661 | 7 of our swing tasks are on that list, but our check mode passed all 19 with the reference fix, so our sandbox has the packages |
| A proposal to find the private tasks by probing, then skip the public half to give private tasks more time | 757626 | Not for us: it games the evaluation, the hosts have been tagged, and it would cost many slots |
| Unanswered questions to the hosts about the 12-hour limit in final scoring, a frozen scorer environment, and the 25 November notebook deadline | 759388 | Section 4.4 |

---

## 4. What to act on

### 4.1 Probe whether skill scripts run on the scorer (new, one slot, no GPU)

**Why it matters.**
- D3 was our best local result: 13 of 30 against B's 10 on dev-30.
- On the leaderboard it drew 8 to 9, the same as everything else. We read that as "the dev set doesn't predict the leaderboard."
- D3's coder relies on a toolkit that a one-call installer agent copies into the sandbox through `run_skill_script`.
- If skill scripts don't run on the scorer, the toolkit was never installed there, and D3's leaderboard draws measured a coder without its tools.

**The probe.** A copy of D3 whose coder checks for the toolkit's marker file first. If the file is missing, it calls submit_patch at once with no edit.
- If skill scripts run, it behaves like D3 and draws about 8 to 9.
- If they don't, it scores 0.00.
- Either result is unambiguous. It costs one slot and no GPU.

**If they don't run,** D3's toolkit idea has never been tested on the scorer. The next step would be to deliver the toolkit without skills, for example by having the coder write it in one heredoc call. That costs one call in a regime where calls are short (section 4.2), and it needs a local test first.

### 4.2 K36: more calls (run, no gain)

The agent runs out of calls before it runs out of time on our swing set: 4 of P2's 5 misses stopped at 28 calls. Leaderboard single draws with 30 to 40 calls (13, 10 and 9) can't separate the idea from noise. So experiment 04 ran K36, which is P2 with 36 calls and nothing else changed, on the 19 swing tasks.

**Result, 2026-11-15:** 14 of 19, the same as P2.
- Mean agent time rose 7%, and no task hit the 8-minute cap, so 36 calls is safe for the 12-hour limit.
- Only one solve traces to the extra calls: fastapi_14485, which P2 lost at call 28 and K36 solved at call 32.
- The three hardest tasks ran out at 36 just as they had at 28.
- By the reading written before the run, K36 is dropped. Details are in [experiments/experiment-04/report.md](../experiments/experiment-04/report.md), section 3.4.

### 4.3 The small-model prize ($10,000)

- **The rule:** the prize goes to the best private score among E2B and E4B submissions, and the entry must be one of the team's two finals (751104).
- **The field is thin:** 2 teams at 0.12 and 21 at 0.10, out of 1,035.
- **The cost to the main track is small.** Our private score is the better of our two finals, so an E4B final gives up only the second 31B draw. The census puts that draw's worth at about 0.9 tasks on average.
- **What it would take:** a working E4B bundle. Scaffolding helps E4B, and a training-free adapter fixes its copying bug (753277, both in the 2026-11-05 digest). One public report says a test-and-fix loop helped a little and forcing longer runs hurt (758969).
- **Status:** never started. It would need its own experiment, GPU runs and a few slots.

### 4.4 Push every candidate's submit notebook before 24 November

Our submissions are made from a notebook version (`kaggle competitions submit -k ... -v N`). If the 25 November publishing deadline also blocks new private versions, any bundle without a pushed submit notebook by then can't be submitted. Pushing costs nothing: submit notebooks run on CPU.

---

## 5. Not pursued

- **Probing the public and private split** (757626): it games the evaluation.
- **LoRA, DPO or weight edits:** still no report of a live gain that held over two draws (758968).
- **Thinking budget** (759329) and **time per task** (759154: 5.5 minutes instead of 4 gave +1.6 points offline, with a 95% interval of −1.6 to +4.7): consistent with experiment 03.
- **Code-graph tools** (756400): no gain, and a nudge to use them delayed the first edit.

---

## Sources

| Id | Title |
| :--- | :--- |
| 751104 | Bonus Prize: Small Model Development ($10,000) |
| 753277 | Gemma's Copying Bug: A One-Tensor Repair |
| 756400 | Audit: 61 of 129 public tasks can't tell agents apart (+ open configs and data) |
| 756587 | Local evals: 27 public fastapi tasks can never pass in the sandbox |
| 756607 | Team up: root cause of the edit_file old_string loss (+1-line fix) and a 286-task eval set |
| 757588 | I reran a public 0.24 bundle unchanged and got 0.17 (data and short paper) |
| 757626 | Probing the public/private split to reallocate time |
| 757661 | Question about the scoring environment for the reference patches |
| 758547 | Skill-only bundle scores 0.00 on the leaderboard but resolves tasks in the harness's Docker mode locally |
| 758854 | Harness pitfalls: no async functions in the code graph; bad skill names score 0.00 |
| 758968 | LoRA habit adapters changed the agent's behaviour offline but not the live score |
| 758969 | Three lessons from 22 submissions: a zip bug, LB noise, and E4B quitting early |
| 759154 | Testing configs offline on the 129 training tasks: my harness and results |
| 759329 | Looking for advice: thinking-budget experiments and a 0.15 → 0.13 repeat run |
| 759388 | Three clarifications: 12-hour limit, scorer environment freeze, submissions after Nov 25 |
| Notebook | `dariushafshar/gemma-4-most-run-public-config-averages-10-58`: census of public config draws, updated 2026-11-14 |
| Notebook | `bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training`: Budget-Fit with 40 calls |
| Notebook | `ryanholbrook/gemma-4-developer-agent-small-model-leaderboard`: the hosts' small-model standings |
