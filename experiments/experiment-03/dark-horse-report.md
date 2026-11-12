# Experiment 03: Dark-horse ideas

**Date:** 2026-11-11.
**Purpose:** choose what goes into the two leaderboard slots left before the GPU quota resets (Thursday 12 and Friday 13 November), and how to spend the roughly 2 hours of GPU that remain.

> **Update, 2026-11-12.** P2, B with an 8-minute cap, drew 13 of 58 against B's 9 (`results.md`, E9). The time cap is the one lever with leaderboard evidence, so DH1's cut from 7 minutes to 6 now goes against it. Any arm below should keep P2's 8 minutes. The recommendation in section 5 predates this result.

A dark horse here is an idea that:
- our bundle lineage has never tried;
- has a plausible mechanism, rooted in what our runs show;
- could move 3 or more hidden tasks, which is the smallest gap the leaderboard can show;
- doesn't depend on the repository.

These ideas trade certainty for upside. Some will do nothing, and a few could hurt.

---

## 1. What every idea must fit

- **The scorer's 12-hour limit.** Experiment 01's projection is (start-up + mean agent seconds × 120 + 30 × 120) / 3600 hours. Staying under about 11 hours needs a mean agent time of roughly 290 s or less. B averaged 245 s. Public estimates put a 7-minute cap at about 40 minutes of margin and an 8-minute cap at about 12 hours, right at the limit, which affects P2. A 6-minute cap leaves about 1.5 hours. Any idea that lengthens runs must buy that time back.
- **Call budgets are per task.** `max_tool_calls` counts every agent's calls together. `get_status` and `submit_patch` are free.
- **The submission format.**
  - YAML only, with a closed set of tools.
  - Four agent classes: `LlmAgent`, `SequentialAgent`, `ParallelAgent` and `LoopAgent`.
  - An `LlmAgent` can save its final text with `output_key`, and another agent can read it as `{name}` in its instruction.
  - `include_contents: none` starts an agent with no conversation history.
- **Prompt rules** (experiments 01 and 02):
  - no brackets, double quotes, backticks or braces other than template variables;
  - no "never";
  - no line starting with `python3`;
  - at most 4,677 characters.
- **Context.** The window is 32,768 tokens. Compaction triggers at 14,336 tokens and leaves a summary, which loses detail.

## 2. What our runs say we lose

From E1, E6 and E7, over 150 graded task runs, 94 of them unsolved:

1. **Multi-file changes stop partway.** 39% of unsolved runs changed only some of the files the reference fix changes. Solve rate is 56% for single-file fixes and 13% for multi-file ones.
2. **Calls run out before time does.** B used all 28 calls in 13 of 30 tasks. The median such run had used 247 s of its 420, and 9 of the 13 had at least 2 minutes left. On fixes over 40 lines, 33 of 50 unsolved runs ended at a cap.
3. **Some runs never edit.** In 16 unsolved runs there was no patch at all, and 14 of those used all their calls without one edit. The patch survives a cap, so these runs simply never wrote anything.
4. **Right files, wrong behaviour.** 29% of unsolved runs changed every file the reference fix changes, and the tests still failed: 43 failures on assertions and 31 on names or signatures.
5. **Finding the file is not the bottleneck.** In D3's dev run, the coder reached the right file by call 2 in most tasks (E1). E6 showed that knowing the project's name doesn't help either.

One finding cuts the other way. In a public analysis of 692 runs, runs that finished in 14 calls or fewer resolved 52% of tasks, against 5% for 15 to 20 calls. Long runs are mostly tasks the model is stuck on, so extra calls may not rescue them.

---

## 3. The ideas

### DH1. Sprint: more, faster steps inside a shorter cap

**What.** Four changes on top of arm L (the change list):
- temperature 1.0 and `top_k` 64, the model card's defaults, instead of 0.2;
- 44 calls instead of 28;
- 6 minutes instead of 7;
- one prompt line asking for terse thinking.

**Why it might work.**
- It goes straight at losses 1 and 2. Runs end at the call cap with minutes left and the change half done, and big fixes need more edits.
- The shorter cap pays for the extra calls under the 12-hour limit.
- Terse thinking makes each step cheaper. A public notebook that added a terse-thinking line drew 0.20.
- Temperature 0.2 is a choice every one of our bundles shares, and so do 148 of 432 public notebooks. The model card recommends 1.0. Low temperature may be feeding the repeat loops we keep seeing, such as P1's reproduction loops.
- The closest public data point is a notebook with 6 minutes, 48 calls and temperature 1.0, which drew 0.20 (11 of 58) in a single draw, above our 9.

**Against.**
- Local tests of temperature 1.0 are mixed: +3 of 129 and +4 of 31 in two reports, no change in another, and more loops at 0.7 in a fourth.
- The 692-run finding above suggests extra calls rarely rescue a stuck run.
- A 6-minute cap cuts runs that would have finished in their seventh minute. B hit the time cap in 4 of 30.

**Risk.** Medium. It is config plus one prompt line, with no new mechanics, but it changes four things at once, so a result can't be pinned on any one of them.
**Build.** 15 minutes.
**What its score tells us.** Above 9 by 3 or more: speed and budget shape matter on the hidden set, worth taking apart next week. 8 or 9: they don't, and we drop the direction. Well below: temperature or the shorter cap hurts.

### DH2. Fresh-context handoff: explorer, then coder

**What.** A `SequentialAgent` with two stages:
- **Explorer:** read-only tools, about 8 calls. It ends by writing a short brief (the files, functions and changes needed, the exact names from the issue, and the tests nearby) into `output_key: brief`.
- **Coder:** `include_contents: none`, with `{problem_description}` and `{brief}` in its instruction. It starts with a clean context holding only the issue and the brief, and has the rest of the calls.

**Why it might work.**
- Exploration output fills the context, triggers compaction, and leaves the coder working from a lossy summary.
- A distilled brief keeps the coder's context small for all its edits, which suits the long multi-file changes we lose (loss 1).
- The brief doubles as the change list.
- `include_contents` and `output_key` are documented harness features, so no tool or code is needed.

**Against.**
- The handoff can lose detail the coder then has to re-read.
- Splitting the work adds a model call and some time.
- Our only multi-agent bundle, D, scored 0.08 because of a defect, so multi-agent bundles need a shakedown before a slot.

**Risk.** Medium to high. New structure, though one the harness documents.
**Build.** About 1 hour, plus a shakedown.
**What its score tells us.** Whether a clean context for the coder pays off. No other idea here tests that.

### DH3. Minimal prompt

**What.** B's settings with a prompt of about 10 lines:
- the budget;
- edit through a heredoc;
- edit by call 10;
- use the issue's names exactly;
- submit.

**Why it might work.** Every scaffolded bundle we've submitted drew 8 or 9, whatever its dev score, so our rules may not matter on the hidden set. One public account says the path from 0.12 to 0.24 came from doing less. A long prompt also costs tokens on every call and brings compaction closer.

**Against.** Some rules have measured value. The heredoc edit rule cut edit failures from 43% to 11%, and prose descriptions instead of literal examples cut malformed calls. Cutting too much brings those failures back.

**Risk.** Low to medium.
**Build.** 30 minutes.
**What its score tells us.** Whether our scaffolding is worth anything on the hidden set. 8 or 9 means it isn't, and we can simplify freely. Above means it was in the way. Below means it helps.

### DH4. Model-card sampling alone

**What.** B with only temperature 1.0 and `top_k` 64.
**Why.** It is DH1's cleanest piece, and its result would read directly.
**Against.** The expected effect is small (+3 or +4 tasks in the best local reports), at the edge of what the leaderboard can show.
**Risk.** Low. **Build.** 5 minutes.
**Use it** if we want a pure measurement instead of a dark horse.

### DH5. Reviewer before submit

**What.** A reviewer with no tools, wrapped as an `agent_tool`. It sees the pinned issue and the coder's diff, and lists requirements the diff misses or gets wrong. The coder calls it once before finishing.
**Why.** Losses 1 and 4: missed places and behaviour the issue states. A fresh reader catches what an author misses.
**Against.**
- It needs the diff passed in as an argument, and a model with 32,768 tokens may not fit a large diff alongside the issue.
- It adds one model call per task.
- It was considered in the brainstorm and set aside.

**Risk.** Medium to high. **Build.** About 1 hour, plus a shakedown.

### DH6. Patch by call 4

**What.** B with the edit deadline moved from call 10 to call 4. Write a complete first attempt straight from the issue and the first search, then refine it.
**Why.** Loss 3: runs that explore until the calls run out. Two public studies agree:
- tasks whose first edit came by call 12 solved 66%, against 33% for calls 13 to 20 and 24% for later ones;
- an edit deadline cut no-edit tasks from 38% to 12%.

Moving the deadline earlier attacks the 14 runs that never edited.

**Against.** Forcing an edit turns some hesitation into wrong edits. A first attempt made without reading enough may anchor the run.
**Risk.** Medium. **Build.** 10 minutes.

### DH7. Parallel exploration

**What.** A `ParallelAgent` running two read-only explorers on different hypotheses, such as the most likely file against the second most likely, before one coder.
**Why.** The model calls would run at the same time on the same server, so exploration takes less wall time.
**Against.**
- It is not clear how the call budget and the shared sandbox behave under parallel branches.
- Exploration isn't our bottleneck (E1).

**Risk.** High, with an unclear gain. **Not recommended now.**

### Set aside

- **Bigger budgets with the same cap,** such as 44 calls at 7 minutes. Mean agent time would rise toward the 12-hour limit, and a timeout loses the whole submission.
- **LoRA fine-tuning.** Public attempts reached at most 0.06 on small models, and there is no time.
- **A second, smaller model for exploration.** Unclear whether the scorer serves two models at once on 4 L4s.

---

## 4. Side by side

| Idea | Targets | Upside | Risk | Build | Needs a shakedown |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DH1 Sprint | Calls running out, half-done multi-file changes, loops | High | Medium | 15 min | Yes, for the time budget |
| DH2 Explorer then coder | Context loss on long changes | High | Medium to high | 1 h | Yes |
| DH3 Minimal prompt | Scaffolding that may not help | Medium | Low to medium | 30 min | Advisable |
| DH4 Sampling alone | Loops | Low to medium | Low | 5 min | No |
| DH5 Reviewer | Missed places, wrong behaviour | Medium | Medium to high | 1 h | Yes |
| DH6 Patch by call 4 | Runs that never edit | Medium | Medium | 10 min | Advisable |
| DH7 Parallel explorers | Wall time | Low | High | 1 h | Yes |

---

## 5. Recommendation

**Two slots and about 2 hours of GPU.** A 6-task shakedown takes 35 to 40 minutes on L4×4. Two of them, run one after the other, use about 80 minutes. That leaves margin, and catches a structural defect before it costs a slot.

| Slot | Submission | Why |
| :--- | :--- | :--- |
| Thursday 12 | **DH1, Sprint** | The biggest upside for the least build risk, and it targets the call cap, which the traces show ends runs with minutes to spare |
| Friday 13 | **DH2, explorer then coder** | The most novel structural bet, and the only test of a clean context for the coder |

**Shakedowns before each slot,** on the same 6 dev tasks P1 used:
- **DH1:** check the time budget. Mean agent time must stay at or under about 290 s, and the call cap should bind less often.
- **DH2:** check that the brief arrives, that the coder edits, and that the calls stay in budget.

A shakedown can't measure a solve rate. It catches breakage.

**Arm L** (the change list) has the strongest evidence behind it. It goes into Sprint, and is first in line for the 37-task comparison after the reset, so its idea is tested either way.

**After the reset.** Daily slots continue. Run B, then the best dark horse, then L on the 37 large-fix tasks, one at a time. From then on, slots go to whatever wins there.

**If you'd rather keep one slot as a probe,** submit L on Thursday and Sprint on Friday. Sprint's build risk is low enough to go without a structural shakedown, but it still needs the time-budget check.
