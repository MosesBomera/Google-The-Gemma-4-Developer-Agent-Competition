# Experiment 03: Our Own Way Past the Pack

Written on 2026-11-10, after arm B scored 0.15. It updates the [brainstorm report](brainstorm-report.md) of 2026-11-07. That report proposed building a second toolkit on D3. B's score changes that.

The report does three things:
- compares the two most-voted public notebooks with our bundles, to find what limits us rather than to copy them;
- explains why our dev wins never reached the leaderboard;
- proposes novel ideas of our own, and a way to choose between them that sees what the leaderboard sees.

Nothing here has run yet.

---

## In plain terms

- **Where we stand.** Every bundle without a known defect has scored 8 or 9 of 58, whatever its dev score (9 to 13 of 30). The pack is at 14 of 58 (0.24, seven teams). The top team is at 17 (0.29).
- **The two public notebooks use our own building blocks:** the same model, sampling and 28 calls. They differ in two ways: 8 minutes instead of 7, and prompt rules for messy repositories (broken tests, missing fixtures, slow suites). Copying them would at best put us level with seven other teams. The way past them has to be our own.
- **Diagnosis: our measurement can't see the hidden set.** Our dev set has four famous repositories with clean tests, and the model already knows where their code lives. The hidden set comes from private repositories. Three separate signals say their tests are often broken or slow there. We tuned for conditions the leaderboard doesn't have. That is why dev wins didn't carry over. It is also why D3's toolkit, which leans on running tests, gained on dev and not on the leaderboard.
- **The plan has three moves.**
  1. **See the hidden set.** Build a disguised, messy copy of our dev tasks. Accept it as the gate only if it reproduces the leaderboard's verdicts on bundles we have already scored.
  2. **Use the daily submission for probes.** Each probe is one change with a large expected effect. First: B without running the test suite. Then: B with 8 minutes.
  3. **Build for unfamiliar, messy repositories.** An issue-aware first stage that finds the code in one call. A background test oracle that tells the model which failures were there before it edited. A rollback at the deadline, as a speculative extra.
- **What to stop.** Building toolkit v2 on D3, and the 36-call budget. B, which is simpler and faster and scores at least as well, becomes the base.

---

## 1. What the two public notebooks show

Both notebooks were read as text and never run: `bliverrigpdoge/lb-0-22-4-config-files-no-training` and `flexonafft/gemma-4-budget-aware-coding-agent-v2`, the most-voted notebook (567 votes).

| | Experiment 01 | B | Public "LB 0.22" | Public "budget-aware v2" |
| :--- | :--- | :--- | :--- | :--- |
| Calls, timeout | 28, 240 s | 28, 240 s | 28, 240 s | 28, 240 s |
| Minutes per task | 7 | 7 | **8** | **8** |
| `thinking_budget` | 4,096 | 2,048 | 4,096 | 4,096 |
| Tools | 6 | 6 | 9: the graph tools are declared, but the prompt forbids them | Same as LB 0.22 |
| Prompt focus | Pacing; run the module's test file after the edit | Same, with the check moved right after the first edit | Messy repositories: what not to do with tests and the environment | The issue as the specification; batched searches; edit recovery |
| Public score | 0.13, 0.15 | 0.15 | 0.22 (its title) | Not scored; the author's previous version scored 0.18 |

- The LB 0.22 notebook calls itself "G4 Sub BF Public", which reads as a Budget-Fit bundle. Experiment 01 came from the same line. It cut Budget-Fit's 8 minutes to 7 to stay safely inside the 12 hours (experiment 01 plan, section 4).
- **What their prompts have that ours lack:**
  - Existing tests may already be broken, with missing fixtures (`/test_data`) or import errors. Ignore those failures and never repair tests.
  - Never run a whole suite: always name one test file.
  - Never search outside `/workspace`. A `ModuleNotFoundError` is not yours to fix.
  - Never finish without a non-empty patch.
  - (v2) The hidden tests were written from the issue, so its names and messages are the specification.
- **What ours says instead.** Run the module's existing test file with `pytest -x`, then make one repair. On a repository whose tests already fail, `-x` stops at the first old failure. The model then spends its one repair on something the issue never mentioned.
- **Limits of this comparison.**
  - The Kaggle CLI doesn't show notebook scores, so linking these notebooks to the 0.24 group is an inference.
  - Nothing public shows what the 0.29 team does.

---

## 2. Why our loop stalls at 8 or 9

| Bundle | Dev, of 30 | Leaderboard, of 58 |
| :--- | ---: | ---: |
| Experiment 01 | 9 | 8, 9 |
| B, pacing | 10 | 9 |
| D, toolkit, with its command-format defect | 12 | 5 |
| D3, toolkit fixed, 36 calls | 13 | 8 |

**Three separate signals say the hidden repositories are messy.**
1. **The harness itself.** Its opening prompt tells the agent not to search outside `/workspace`, and that "if imports fail, the issue is in the source code". It also has a switch, `enable_sandbox_testing=False`, that disables pytest "to avoid test sweeps and pre-existing environment failure loops" (swegemma 0.2.11, `harness/agent_runner.py`, lines 398 to 405). Its authors have seen those loops.
2. **The public prompts.** Their rules, listed above, name specific failures: missing fixtures, environment import errors, and suites that time out.
3. **The forum (756587).** 27 fastapi tasks can't pass in sandboxes that lack two test packages.

**Our dev set has none of this.**
- It has four repositories the model has read many times, and their tests run.
- The model often knows which file to open before it searches. Finding the code, which is the hard part on a private repository, is nearly free on dev.

**What that explains.**
- D3's toolkit ran tests on the original code and after each edit. That paid off on clean repositories: 13 against B's 10. It didn't pay off on the leaderboard: 8 against B's 9.
- More generally, any change that works through known layouts or healthy tests will look good on dev and do nothing on the hidden set.

**What follows.** A gate that can't see these conditions can't choose between ideas, however good the ideas are. Fixing the gate comes first.

---

## 3. Move 1: a gate that sees the hidden set

### 3.1 A disguised, messy dev set (new)

1. **Disguise.** Apply one consistent rename map per task to the source, the tests, the issue text and the reference patch. It covers the top-level package name, its distinctive module names, and project names inside strings. Delete the README, docs, changelogs and packaging metadata that name the project. Squash the git history to one commit.
2. **Mess.** Plant conditions only in test files the hidden tests don't use:
   - one test module that fails to import, as if an optional dependency were missing;
   - one test that already fails;
   - a slow fixture, so that a whole-suite run takes minutes.

   Vary these from task to task, and record what was planted where.
3. **Validate** in the scorer-like sandbox. The renamed reference patch must pass the renamed hidden tests. The unpatched code must fail them. The planted problems must not touch the hidden tests. Drop any task that fails a check.

It costs CPU time only, and reuses our snapshots and sandbox.

### 3.2 Accept it only if it reproduces the leaderboard

We have five leaderboard results on four bundles. A gate is useful only if it ranks them as the leaderboard did: D lowest, and experiment 01, B and D3 within about a task of each other.

- **Cheapest test: run B and D3 on it,** at about 2.3 h of L4×4 each. D3 leads B by 3 on plain dev. The gate is seeing what the leaderboard sees if, on the new set:
  - the two come out level;
  - B's solve rate falls from 33% toward the leaderboard's 15%.
- **Add D if quota allows.** It should fall furthest.
- **Fallback if building the set stalls:** OOD-44 (experiment 01 results, section 2.2). It costs 4.5 h per bundle, and it runs on a third-party harness that has to be read in full first.

### 3.3 What it buys

- Every later idea is chosen on this set.
- It measures how much memory inflates our dev results. Compare how often the first file the model opens is the file the reference patch changes, before and after the disguise.

---

## 4. Move 2: probes on the leaderboard

We get one submission a day, and a slot that isn't used is lost. A single draw moves by about a task, so each probe changes one thing that could plausibly move the score by 3 or more.

| Probe | Change from B | If it rises | If it falls |
| :--- | :--- | :--- | :--- |
| **P1: check the fix without the test suite** | Replace "run the module's test file with `-x`, repair once" with: write one `python3 -c` check whose asserts come from the issue, and run it before the edit (it should fail) and after (it should pass). Never run the existing tests | Running existing tests costs us on the hidden repositories; M2 (below) becomes the priority | Tests help even there; telling old failures from new ones matters less than reaching the tests |
| **P2: 8 minutes** | `max_time_minutes` 7 → 8, with the prompt updated to match | Time runs out on hidden tasks, so every mechanism must save time | Time isn't the limit; put the effort into finding the code and getting it right |

- **P1 is our own question.** The harness's pytest switch shows its authors worried about the same loops, and none of the public bundles goes this far.
- **P2 is one knob, used as a measurement.** At 7 minutes, B projected 8.86 h against the 12-hour limit. Recheck that projection at 8 minutes before submitting.
- **How to build them.** Both are small edits of B. Build each with its own bundle, recorded hash and submission notebook, in this experiment's folder.

---

## 5. Move 3: mechanisms for unfamiliar, messy repositories

**The principle comes from our own traces:** the model ignores prompt rules, but it acts on what a script prints. The public bundles fight messy repositories with rules. We give the model facts about the repository in front of it.

### M1. An issue-aware first stage (new)

- **The brainstorm missed this.** It assumed the installer can't see the issue (sections 3.5 and N7). It can. The harness puts the issue into session state as `problem_description` (`harness/agent_runner.py`, lines 676 to 678), and an agent's instruction can include it with `{problem_description}`.
- **What the stage does.** In its one call, it passes the issue's distinctive terms to a script. D3's design already pays for that call. The script's output reaches the coder before the coder's first thought. It shows:
  - where each term is defined and assigned, with the enclosing function, rarest terms first;
  - the test files that import those modules;
  - facts about the environment: whether the package imports, which of those test files collect on the original code, and how long they take.
- It also starts M2's baseline on those test files.
- **Why it should transfer.** On dev, the model often knows the file before it searches. On a private repository it doesn't. This turns 3 to 6 exploration calls into one.
- **Risks.**
  - The skill call passes its arguments as an array, and a malformed array can hang the server for the rest of the run (753973). Pass the terms as one string, and put the call through the parser go/no-go.
  - The stage's own thinking adds about 10 to 20 s.

### M2. A background test oracle (a new version of brainstorm idea N1)

- **At time zero, on the original code,** it runs the related test files, detached and at low priority, and records each test's outcome.
  - The working tree is never swapped, so the bug that lost edits in `check.py` can't happen.
  - The 60-s baseline no longer runs in the foreground.
- **While the model thinks,** which is 92% of a task's time, it reruns those tests whenever a source file changes.
- **A `t` command prints the latest result at once:**
  - new failures, which are the model's;
  - failures that were there before any edit, which are not the model's and should be ignored;
  - passes;
  - how old the result is.
- **Facts instead of a rule.** The model sees that these 3 failures existed before its edit, instead of a rule saying tests may be broken. A check still costs a call, but almost no time.
- **How it differs from N1.**
  - It runs related tests only. A whole-suite coverage map may never finish on a slow private suite.
  - It reruns them continuously.
  - Its main job is labelling old failures, not finding regressions.
- **Risks.**
  - Detaching under Docker (check G1, still untested).
  - The 4 GiB memory limit.
  - Flaky tests: rerun a failure once before reporting it.
  - Competing for CPU with the model's own commands: run at low priority with `nice`.

### M3. A rollback at the deadline (speculative)

- **The problem.** When time runs out, the working tree is graded as it stands. A task cut off in the middle of an edit can leave a file that doesn't compile.
- **The idea.** A detached watchdog snapshots every state where the edited files compile and the package imports. About 15 s before the time cap, if the tree is broken, it restores the last good snapshot.
- **Limits.**
  - It helps only tasks stopped by the time cap. That was 1 of 30 in D3 on dev, and is unknown on hidden tasks.
  - It can't help tasks stopped by the call cap, which end without warning.
- **Check the competition rules first.** This is our agent's own code acting in its sandbox, but it changes files after the model's last action.

### Kept from the brainstorm

- **`edit.py` (N2).** It doesn't depend on healthy tests.
- **Arm C** (the pinned issue and the state line).

**Set aside for now:** the whole-suite coverage map (N1 as designed), 36 calls, and D3 as the base.

---

## 6. Order of work

| Step | What | Cost | Decision it feeds |
| ---: | :--- | :--- | :--- |
| 1 | Copy B into this experiment; build and hash-check P1 and P2 | CPU, under an hour | — |
| 2 | Submit P1 at the next slot, P2 the day after | Two slots | Do test runs hurt on hidden repositories? Does time run out? |
| 3 | Build the disguised, messy set: the rename tool, the planted problems, validation | CPU, 1 to 2 days | — |
| 4 | Calibration: B and D3 on the new set | About 4.5 h of L4×4 | Does the gate see what the leaderboard sees? |
| 5 | M1 and M2 on B. First the CPU checks: G1 detach, in the subprocess sandbox and in Docker, plus timing and memory on two disguised repositories. Then a 3-task shakedown, then the gate | CPU, then about 2.5 h of L4×4 per arm | Promote or drop |
| 6 | Submit what passes the gate. M3 only after a rules check | One slot each | — |

---

## 7. Decisions needed

1. Make B the base instead of D3.
2. Use the next two submissions for P1 and P2.
3. Spend about 4.5 h of GPU on calibration before running any new arm.
4. Is M3 worth a rules check?
