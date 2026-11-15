# Experiment 04: Sub-Agent Review

**Written:** 2026-11-15. **Sources read:** the harness wheels, our own runs, 1,488 paper-track writeups, the forum since 2026-11-05 and the notebooks that looked relevant.

This reviews one idea: a main agent whose prompt only says which sub-agents to use, so that it is forced to delegate. It asks whether that forcing works and whether it could perform well. The arms, the swing set and the round-1 results it refers to are in `report.md`.

---

## 1. Summary

- **The forcing works, but the tool list does it, not the brief prompt.** If the main agent holds only sub-agents and `submit_patch`, it can't touch the repository itself. A brief prompt on its own forces nothing.
- **Only one kind of sub-agent design has outside support.** That is a main agent with a one-line prompt that hands the whole task to one solver sub-agent, the single agent unchanged. It works because the harness doesn't compact a sub-agent's history. The best study measured +5 tasks in 112 paired runs (p = 0.38), with time-cap stops falling from 71 to 30 (126098, section 5.1).
- **Splitting the work between agents has no support.** A planner, scout, localizer, reviewer or analyzer tied or lost in every matched test found. Prompt limits on a sub-agent's calls were overrun every time they were measured (section 5.3).
- **Round 1 weakens the case for us.** On the swing set the call cap binds, not the time cap. Keeping the issue in view (C8G) didn't change solves, and three tasks run out at any budget (section 6).
- **Recommendation:** build the solver-only design, S1 (section 7), as a low-priority dark horse. Its swing run is a safety check, not a test for a gain, because the swing set can't show the gain it targets (section 8). Don't build any design that splits the work.

---

## 2. The idea, as asked

- The main agent's prompt is brief. It names the sub-agents to use and little else.
- The hope is that a brief prompt leaves the main agent no choice but to delegate, and that delegation performs well.
- So the review asks two things: does the main agent actually delegate, and does performance hold up?

---

## 3. What makes our runs fail

**On the swing set (`report.md`, section 3.4):**
- P2 solved 14 of 19. Four of its five misses stopped at the 28-call cap, and two of those never made an edit (fastapi_14459, rich_3777). The fifth submitted a wrong fix.
- No P2 run stopped at the 8-minute cap. The call cap binds, not the time cap.

**In experiment 03's 94 unsolved runs (its report, E7):**
- 40 submitted a fix that failed the tests, and 54 stopped at a cap.
- Of the 78 that failed tests, 74 got the behaviour or an interface wrong. The agent reaches a file the fix changes in 89% of attempts (126068).

**By fix size (experiment 03, E7):**
- Fixes that touch two or more files are solved 8 to 20% of the time.
- Fixes over 150 lines are never solved. The hidden set leans toward large fixes.

**The 12-hour limit:** P2's projected scorer run comes within about 25 minutes of it, so anything that adds time per task is a risk.

**What this means for any sub-agent design:** the agent doesn't need help finding the file. It runs short of calls and writes the wrong fix in the right place. A design that adds calls or handoffs before the first edit makes the main failure worse.

---

## 4. What the harness does with sub-agents

Read from the code of google-adk 1.36.1, swegemma 0.2.11 and adk-submission 0.2.13, the versions the scorer runs.

| Fact | Where | What it means |
| :--- | :--- | :--- |
| Only an `agent_tool` returns its result to the main agent | `google/adk/tools/agent_tool.py` | A `sub_agents` transfer hands control over for good. A `SequentialAgent` runs fixed stages. Neither is "delegate, then use the answer" |
| An `agent_tool` call costs no tool call, but every tool call inside the sub-agent does | `swegemma/tools/base.py`, `budget_gated` | Sub-agents share the main agent's 28 calls and 8 minutes. Handing over costs model time but no calls |
| The sub-agent runs in a fresh session. It gets session state, so `{problem_description}` works, and the `request` text | `agent_tool.py`, `run_async` | It doesn't see the harness's first message: the repo tree, the budget lines and the environment rules |
| Compaction is set on the App, and the sub-agent's runner is built from the agent alone | `swegemma/harness/agent_runner.py`, around line 694 | **The sub-agent is never compacted.** It keeps the issue, the files it read and its own reasoning, but a long run can overflow the 32k context |
| The retry, tool-error and logging plugins carry over to the sub-agent | `agent_tool.py` | A crash inside the sub-agent comes back to the main agent as a tool error. The logs record the sub-agent's calls |
| `skip_summarization: true` makes each sub-agent return end the main agent's turn | `google/adk/events/event.py`, `is_final_response` | The harness then sends its nudge, "…or call submit_patch". The README recommends `true`, but `false` keeps the main agent working in the same turn. Writeup 117188 confirmed this independently |
| The 8-minute limit wraps the whole run, sub-agents included | `agent_runner.py`, `asyncio.timeout` | If time runs out inside a sub-agent, the tree is still graded as it stands |

---

## 5. Outside evidence

Numbers like (126098) are paper-track writeup ids. All results are as their authors report them.

### 5.1 For: one solver behind a main agent

**Working Memory Is the Bottleneck (126098).** This is the strongest evidence, and the design is the idea in section 2.
- **Design:**
  - The main agent, called the conductor, has two tools, `solve` and `submit_patch`, with 512 output tokens and a thinking budget of 128.
  - It is told to call `solve` once with "Fix the issue." and then submit.
  - The solver is their single agent, with the harness's task instructions moved into its prompt.
  - If the solver overflows the context, the error goes back to the conductor, which submits the tree.
- **Did the main agent delegate?** Yes, in 111 of 112 runs.
- **Results:**
  - 48 vs 43 solved over 112 paired runs, +13/−8 (p = 0.38).
  - Time-cap stops fell from 71 to 30.
  - On Kaggle's hardware it solved 13 of 40, against 10 of 40 for the single agent in an earlier session, so not paired. Mean time was 243 s against 284 s.
- **The mechanism checks out.** Switching compaction off locally, as a reference, gained in the same direction: 44 vs 37 of 112, with cap hits falling from 66 to 21 and re-reads from 228 to 106.
- **Where the gain came from:** more runs finishing. The first edit didn't come earlier.
- **The risk on Kaggle's hardware:**
  - vLLM there doesn't parse a tool call with a malformed header, so the call arrives as text.
  - A single agent gets nudged and retries, but a sub-agent just stops.
  - That cut the solver short in 4 of 40 runs of the submitted design, and in 13 of 120 runs across three variants.
- **Their setting differs from ours:** 5.5 minutes and 50 to 70 calls per task, so time bound their runs and calls didn't.

**Idris, *Git History as a Gym* (dataset `muhammedidris28/gemma4-agent-runs`).** This team published the pattern first.
- **Design:** v18 is a lead agent whose only tool is the solver, with `skip_summarization: true`, 5.5 minutes and up to 100 calls.
- **Results:** 18 vs 20 solved over 46 tasks, with 5 context overflows and one leaderboard draw of 0.15. Compactions fell from 65 to 0 and mean time from 263 s to 252 s.
- The team then dropped the design.

### 5.2 For, against a weak baseline: stages fixed by tool lists

**Rules in the tools, not the prompt (125190).**
- **Design:** a `SequentialAgent` of three stages: an analyst that can't write, a fixer that runs no tests, and a verifier that repairs and submits.
- **Results:** it raised their public score from 0.05–0.10 for single agents to 0.15 at best, across six submissions of 0.08 to 0.15.
  - Splitting the stages cut empty patches from 14 to 6.
  - Their single-agent baseline was weak, and 0.15 is about our lineage's mean of 9 of 58.
- **Prompt rules were ignored all four times they were tested.** For example, 11 of 20 analysts went over a 12-call limit.

### 5.3 Against: dividing the work between agents

| Writeup | Design | Result |
| :--- | :--- | :--- |
| Less Scaffold, Same Fixes? (125969) | Optional read-only localizer as an `agent_tool` | Called in 1 of 21 runs. 7 of 21 solved vs 9 of 21 without it. The authors conclude scaffolding has to be forced or trained in |
| Prompt-Level Budget Constraints Do Not Bind (120654) | Planner then coder, sharing 20 calls | The planner used a median of 14 calls against its share of 8. Handing over after call 14 left a patch in 18% of tasks, and after call 18 in none. Held out: 10 vs 8 of 63, p = 0.73 |
| Thirty-Nine Changes, One Baseline (125397) | Planner, reviewer and scout stages | Planner 0.0 points, reviewer −2.5. A scout told to call its tool once made 7, 8, 30 and 33 calls. Forced onto 80 real patches, reviewers rescued 1 and broke 4 |
| Triage, Don't Fix (123077) | Localizer then reproducer | The localizer ignored its 10-call share (median 15 to 17). Worse on every measure, with 20 runs at the time limit against 5 |
| Graft (124670) | Analyzer sub-agent | 4 of 10 vs 6 of 10, at 299 s vs 190 s per task. Projected 10 hours for 120 tasks |
| Gemma 4 DevAgent (118392) | Analyzer removed, along with other changes | 0.12 to 0.18. Handoffs lost exact line numbers and whitespace |
| What Actually Limits an Offline 31B Coding Agent? (122832) | A gathering stage enforced by a script | Followed in 28 of 28 tasks. 9 vs 10 solved, and mean time rose from 510 s to 710 s |
| One Agent, Many Scores (125758) | Twelve designs, sub-agents among them | All drew 7 to 11 of 58 |
| Working Memory Is the Bottleneck (126098), section 6 | Five parallel solvers with a vote; a finisher agent | Parallel solvers each made about half a single agent's progress. The finisher changed nothing in 38 hand-backs |

**Why these lose:** sub-agents share one budget, and a prompt can't split it. The first stage overspends, and the coder re-reads what the scout already read, spending the calls our failing runs run out of.

### 5.4 Forum and notebooks

- **Forum since 2026-11-05:** nothing new on sub-agents. Thread 754636 explains why `SequentialAgent` pipelines collapse to 0.06–0.08: a continuation nudge restarts the pipeline at its first stage, and stage 2 compacts after one or two calls.
- **Notebooks:** no public notebook shows a sub-agent bundle above the single-agent group.
  - The "0.12 to 0.24" notebook records analyzer-plus-coder bundles at 0.08 to 0.12.
  - Idris's 0.24 draw (v24) came from a single agent with 28 calls and 8 minutes.

---

## 6. What round 1 changes

The outside evidence was gathered on 2026-11-14. Round 1 has since run (`report.md`, section 3.4).

- **L8 lost 3 tasks by spending calls.** It solved 11 against P2's 14, with 12 call-cap stops against 5. Anything that adds calls before the first edit costs solves here. That rules out a scout ahead of the coder.
- **C8G kept the issue in view and tied P2.** It solved 14 of 19, with the issue confirmed in every prompt, and drew 7 of 58 on the leaderboard. Keeping the issue in view is half of what escaping compaction offers, and so far it shows nothing.
- **K36 shows the hard misses don't depend on budget.** At 36 calls it solved 14, and fastapi_14459, rich_3777 and rich_3782 ran out at any budget. The swing set's open tasks are now these three.
- **Our runs compact about once per task.** Re-reading after a compaction costs about 2% of calls (experiment 02's results, compaction re-reads). That is the most calls S1 could save.

**What this leaves S1:**
- On the swing set, S1 can only show a gain by solving one of the three hard tasks, which is unlikely.
- Its plausible benefit is on the hidden set, where fixes are larger and runs longer. There it would save about 19 s per compaction, roughly 38 minutes over 120 tasks, and keep exact file contents in view on long fixes.
- Neither benefit can be measured locally.

---

## 7. S1: the refined design

S1 is P2 inside a sub-agent. Only the structure changes.

```yaml
# agent.yaml
name: conductor
model: gemma-4-31b-it-qat-w4a16-ct
instruction: !include prompts/conductor.md
generate_content_config: !include configs/conductor.yaml   # 512 output tokens, thinking budget 128
tools:
  - agent_tool:
      config_path: sub_agents/solver.yaml
      skip_summarization: false
  - submit_patch
```

```yaml
# sub_agents/solver.yaml
name: solver
model: gemma-4-31b-it-qat-w4a16-ct
instruction: !include ../prompts/solver.md    # P2's prompt, plus {problem_description} and the harness rules it won't see
generate_content_config: !include ../configs/solver.yaml   # P2's sampling, max_output_tokens 4096
tools:
  - run_command
  - read_file
  - edit_file
  - write_file
  - get_status
  - submit_patch
```

- **The conductor's prompt, in two lines:** call `solve` with "Fix the issue." If it returns without a submitted patch and time remains, call it once more with "The tree already has your edits; check git diff and finish." Then call `submit_patch`.
- **The second call** is the fix for the stopped-solver risk in 5.1. The second solver starts with a fresh context but sees the edits already made.
- **The solver's output is limited to 4,096 tokens,** the guard from C8G, so the uncompacted context can grow to about 28k tokens.
- **Budgets stay at P2's:** 28 calls and 8 minutes. `max_turns` rises from 80 to 120, because the solver's model calls count as turns.
- **The solver's prompt gains P2's environment rules** from the harness's first message. It can't get the repo tree, which isn't in session state. Its first-edit call has to be checked against P2's, because one extra call before the first edit is what cost L8 its tasks.
- **Before any GPU run:** compile S1 with the scorer's `adk_submission` and check that every agent declares the one model.

---

## 8. How to read it, written before any result

**The swing run is a safety check.** It can't show S1's gain (section 6), so it decides only whether S1 is safe to submit.

| Check | Passes when |
| :--- | :--- |
| No break | A patch in at least 16 of 19 tasks, and no agent errors other than the caps |
| Delegation | The conductor calls `solve` in all 19 tasks |
| Context overflows | 2 or fewer |
| Solver stopped by an unparsed tool call | 2 or fewer |
| Time | Mean agent time no more than 10% above P2's, and no more than 2 more stops at the 8-minute cap than P2 |
| Calls before the first edit | Median first-edit call no more than 1 later than P2's (13) |

| Solves, with every check passing | Reading |
| :--- | :--- |
| 14 or more | Safe. S1 takes a leaderboard slot as a dark horse, and its draws are pooled like the others |
| 12 or 13 | Hold. Look at which tasks were lost and why before deciding |
| 11 or fewer, or any check failing | Drop |

**Cost:** about 3.2 hours of quota for one swing run, because the 4-GPU L4 is charged at double the run time. A 3-task shakedown first adds about 0.6 hours. About 12 of the week's 30 hours are used, and the quota resets on Friday 20 November at about 23:59 UTC.

---

## 9. Recommendation

1. **Don't build any design that splits the work** between a planner, scout, localizer, reviewer or analyzer. The outside evidence is consistently against it, and round 1 shows why: extra calls before the first edit cost solves.
2. **S1 is the one sub-agent design worth a run,** because it is the idea in section 2 in the form the evidence supports. It ranks below any arm that targets the three hard swing tasks or saves calls, because its benefit lies where our local test can't see it.
3. **If quota allows, run S1 once on the swing set** after a CPU compile and a 3-task shakedown, and read it against section 8. If it is safe, give it a leaderboard slot. Slots no candidate needs go to repeat draws anyway, so a dark horse costs little.
4. **The drop list in `report.md` is corrected,** in section 5. It said multi-agent designs "tied or lost in every matched public test". That holds for designs that split the work, but not for the solver-only design in 5.1. S1 is added to section 5's table of ideas.

---

## Sources

**Paper-track writeups,** from the harvest of 2026-11-13 (see `docs/paper-track-writeups-digest.md` for how it was made):

| Id | Title | Used for |
| :--- | :--- | :--- |
| 126098 | Working Memory Is the Bottleneck: Compaction and Thoughts in a 5.5-Minute Agent | The conductor design, and the parallel-solver and finisher results |
| 125190 | Rules in the tools, not the prompt | Stages fixed by tool lists; prompt rules ignored |
| 125969 | Less Scaffold, Same Fixes? Delegation, Skills, Harness Fidelity | An optional localizer called in 1 of 21 runs |
| 120654 | Prompt-Level Budget Constraints Do Not Bind | Planner overspending; patches by handoff timing |
| 125397 | Thirty-Nine Changes, One Baseline | Planner, reviewer and scout results; scouts without a call limit |
| 123077 | Triage, Don't Fix | Localizer then reproducer |
| 124670 | Graft: Pacing, Hygiene, and the Limits of Prompt Iteration | Analyzer sub-agent |
| 118392 | Gemma 4 DevAgent | Analyzer removed, 0.12 to 0.18 |
| 122832 | What Actually Limits an Offline 31B Coding Agent? | A gathering stage enforced by a script |
| 125758 | One Agent, Many Scores | Twelve designs within 7 to 11 of 58 |
| 117188 | Continuation Is a Context Operation | Where continuation nudges go; `skip_summarization` |
| 126068 | The Gemma 4 Repair Record | 89% of attempts reach a file the fix changes |
| 125525 | The Coordination Tax | A proposal with no results; not used as evidence |

**Other sources:**
- Kaggle dataset `muhammedidris28/gemma4-agent-runs` (Apache 2.0): v18 and v24 configurations, `runs.jsonl`, `leaderboard.json`.
- Forum thread 754636: harness problems with `SequentialAgent` pipelines.
- Notebook `hitarthjain0/gemma-4-agent-what-took-lb-0-12-0-24`: analyzer-plus-coder scores.
- Kaggle dataset `metric/gemma-4-developer-agent-wheelhouse`: the harness wheels read in section 4.
