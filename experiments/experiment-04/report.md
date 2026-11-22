# Experiment 04: Report

**Last updated:** 2026-11-16. **Started:** 2026-11-14. **Competition ends:** 2 December 2026, 23:59 UTC.

This is the one report for experiment 04. Sections 1 to 4 are the plan; the appendix keeps the records.

---

## 1. Why a new experiment

Experiment 03 closed on 2026-11-14 (its `report.md`, section 3.1):
- **The time cap isn't the lever.** P2, at 8 minutes, drew 13 and then 9 with the same zip. P3, at 9 minutes, drew 8.
- **Our lineage sits at about 9 of 58.** The eight draws of our working bundles (8, 9, 8, 9, 7, 13, 8, 9) fit one mean of about 9, with an SD of 1.8.
- **The leaderboard can only confirm large gains.** The paper-track writeups put the same-bundle SD at about 1.7 tasks (`docs/paper-track-writeups-digest.md`, section 1). Telling apart two bundles 2 tasks apart would take about 12 draws each, and we get one slot a day.

So experiment 04 changes two things:
- **A different kind of idea.** It targets what goes wrong after the agent finds the right file, not the time budget.
- **Decisions come from a local test on tasks the agent sometimes solves** (section 3). Leaderboard slots are for large gains and for pooled means at the final pick.

---

## 2. Arms

| Arm | Hash | What it is | Why |
| :--- | :--- | :--- | :--- |
| **P2, base** | `d630add91fc9` | Experiment 03's P2, byte for byte: B with 8 minutes | The base. It averages 11 over two draws, and nothing shows 8 minutes hurts |
| **L8, names file** | `aa95e0624722` | P2 plus a names-and-places file before the first edit, one search for the changed names afterwards, whole-function edits, and a finish step that checks the diff against the file. Output guard 4,096 | Goes at the agent's most common mistake (section 2.1) |
| **C8G, issue kept in view** | `6495d05dd379` | Experiment 03's C8 with the output guard: P2 plus a state line at the start of every thinking step, and the issue repeated at the end of the prompt | Compaction drops the issue (section 2.2) |
| **C8S, dark horse** | `296dbb00bae7` | C8G with its state line shown as a filled-in example rather than described. Rebuilt on 2026-11-14 without L8's parts, because L8 failed the time check | C8G's state line, delivered the way digest section 3.2 says gets followed (section 2.3) |
| **K36, more calls** | `0c13dbf1b669` | P2 with 36 tool calls instead of 28, and the prompt's budget line saying 36. The pacing marks at calls 10 and 20 stay | On the swing set the call cap binds, not the time cap (section 2.4) |
| **R1, numbered reads** | `5c14fa1d5b97` | P2 without `read_file`. The agent reads code through run_command, as numbered line ranges, up to two ranges per call | A quarter of reads miss their range, and repeat reads crowd the runs that hit the call cap (section 2.5) |
| **Q1, skill-script probe** | `3f352856d7c6` | Experiment 02's D3, except that its installer submits an empty patch when the install doesn't report TOOLKIT READY | Whether D3's toolkit ever installed on the scorer (section 2.6) |
| **S1, conductor** | `d628c5757621` | A conductor that hands the whole task to P2, run as an `agent_tool` sub-agent called `solve`, then checks get_status and ends the task. `solve` is P2 with three additions and the output guard | The sub-agent is never compacted, so it keeps the issue, what it read and its own reasoning to the end (section 2.7) |
| **S2, spec and check** | `3cf62d5a7bb3` | S1 plus two helpers with no tools: `spec` writes what the fix must match before the solver starts, and `check` compares the submitted diff with the issue afterwards. A GAP sends the solver back once | Helpers without tools cost time but no tool calls, so they can go at the wrong-fix-in-the-right-place loss without L8's cost (section 2.8) |
| **S3, recovery** | `b24ecaa6baf3` | S2 without spec. The solver sees its own last message, so a restart can remake a tool call it wrote as text; up to 2 restarts; check flags only exact names, messages, parameters and values; the conductor submits only if nothing was submitted | The gaps S2's 5-task run found (section 2.9) |
| **S4, room** | `5e08ea55a1c9` | S3 with two changes to the solver's sampling: `max_output_tokens` 3,072 instead of 4,096, and `include_thoughts: false`, so its earlier thinking is left out of its history | The uncompacted solver came within 244 tokens of the 32k context (section 2.10) |
| **T1, sampling** | `4ed166c0d0bb` | P2 with temperature 1.0 and `top_k` 64 (4.4, number 5) | The last untested idea on the list; the fallback if S3 draws 7 or less (section 2.10) |

Each arm is byte for byte P2 outside the change described.

**The output guard** is `max_output_tokens` 4,096 instead of 8,192.
- **Why it's safe:** our largest normal call wrote 2,121 tokens. Across about 2,000 calls in experiment 03's logs, the only call to reach 8,192 was C8's runaway closing message (experiment 03, E10).
- **What it does:** it halves what such a runaway can cost.
- **Why P2 doesn't get it:** P2 stays exactly as it was submitted, so it remains the reference.

### 2.1 L8: write down the exact names before editing

**The evidence** (digest, section 3.1):
- About half of wrong fixes used a different function name, message or behaviour from the one the hidden tests check, and the issue never said which (124875; 28 of 57 in 124894).
- In 53% of failed attempts, the agent had already changed a file the reference fix changes (126068).
- One team had the agent write `/tmp/names.txt` before its first edit. It gained 3 of 37 and lost none (124688). That could be luck, and more of its runs hit the time limit.

**How L8 differs from experiment 03's L:**
- The change list moves from the thinking into a file, and gains the names part. One run_command writes both parts:
  - **Names:** every function, class, parameter, attribute and message text the tests could use, spelled as the issue gives it, or as neighbouring code spells similar names.
  - **Places:** every function, method and file to change, including twins, aliases, other constructors and re-exports.
- The step is a labelled paragraph of its own, not a bullet in the plan list. An opening line naming one action was followed in 74 of 74 runs, while the same step as item 0 of a list was skipped in 11 of 12 (125536).
- The finish step shows the status, the diff and the file in one call, and checks the diff against both parts.

**Cost:** one extra call, and some extra writing per task. The time check in section 3.3 covers this.

### 2.2 C8G: keep the issue in view

- Compaction dropped the original issue in 357 of 357 cases (125536).
- C8 copies the issue into the standing instructions, which compaction keeps.
- Experiment 03's six-task test (E10) solved the same 3 tasks as B. The issue arrived, nothing broke, and time per call matched B's apart from one runaway closing message. The guard is the fix experiment 03 proposed for that runaway.
- **Expect a modest effect.** Runs that never needed a summary solved 63% of tasks, against 36% for runs that did (125691). Most of that gap comes from long runs failing more often anyway (125712), so keeping the issue in view can recover only part of it.

### 2.3 C8S: the state line, shown rather than told

**Rebuilt on 2026-11-14.**
- **The first build** stacked C8G and all of L8, with the names file also shown as a filled-in example. Its hash was `289b0ef847c7`; it never ran and was never submitted.
- **Why it changed:** its first condition for a slot was that L8 pass the time check. L8 failed it (section 3.4), so C8S was rebuilt as this section said it would be: C8G with only the template state line.
- **What differs from C8G:** only the four lines of the state-line paragraph in `prompts/system.md`. Its prompt is 3,227 characters, under the 4,677 limit.

**The delivery, from digest section 3.2:**
- **The state line is a filled-in example,** not a description: *State. Read: headers.py, test_headers.py. Edited: headers.py. Last check: 2 tests fail. Next: fix the error message.*
- Templates get used where general rules get ignored (118971).
- Experiment 03's six-task test hints that C8's described state line was skipped: thinking per call stayed at 618 characters against B's 620. C8G's round-1 run logs the thinking text, so it shows directly how often the described line is written.

**It is a smaller swing than first planned.** It changes how one instruction is delivered, so a gain large enough to see in one draw is unlikely. Its slot is a draw of the C8G line with a state line the agent is more likely to follow.

**Before it takes a slot:**
- ~~L8's round-1 run passes the time check in 3.3.~~ Failed, hence the rebuild.
- **Neither L8's nor C8G's round-1 run breaks,** meaning a patch in at least 16 of 19 tasks and no agent errors other than the caps. L8's didn't break: 16 patches, no errors. C8G's didn't either: 17 patches, and its one error was the 8-minute cap (3.4). **Met on 2026-11-14.**

### 2.4 K36: more calls

**Built on 2026-11-15, after round 1.**
- **Why:** on the swing set the agent runs out of calls before it runs out of time. 4 of P2's 5 misses stopped at 28 calls, and none at 8 minutes. L8 lost its 3 tasks by spending calls (3.4).
- **What changes:** `max_tool_calls` 36 instead of 28, and the prompt's "You have 28 tool calls" says 36. The pacing marks stay as they are: check get_status at calls 10 and 20, and no new exploration after call 20. So the extra calls give room to finish rather than to explore longer. One change, so the run reads cleanly against P2's.
- **Earlier evidence:**
  - Experiment 02's D3 used 36 calls, together with its toolkit and at 7 minutes, and drew 8 to 9.
  - Public single draws with 30 to 40 calls drew 10, 13 and 9 (`docs/forum-and-leaderboard-scan-2026-11-15.md`).
  - None of these separates more calls from noise, and none ran on top of P2.
- **The risk is the 12-hour limit.** The scorer allows a mean of about 327 s per task, and more calls lengthen the runs that use them. The time check in 3.3 applies, and so does the call-cap and time-cap count.

**Reading, written before the result:**

| K36 against P2's 14 | Reading |
| :--- | :--- |
| 16 or more, with the time check passing | A lead. Run K36 and P2 again before any slot |
| 15, with the time check passing | Weak. One more run if quota allows |
| 14 or fewer | No gain on the tasks that hit the call cap. Drop |
| Time check failing at any score | Not safe for the 12-hour limit as built |

### 2.5 R1: read code through run_command, with line numbers

**Built on 2026-11-16.** Hash `5c14fa1d5b97`.

**The evidence.** It comes from the traces of P2's, C8G's and K36's swing runs: 57 task runs, counted by `tools/read_waste.py`. A repeat read is one where at least 80% of the requested lines had already been shown in that task.

| | P2 | C8G | K36 |
| :--- | ---: | ---: | ---: |
| read_file calls, and their share of counted calls | 145 (31%) | 124 (29%) | 140 (28%) |
| Reads without a clean range | 41 (28%) | 28 (23%) | 35 (25%) |
| Reads with a corrupted argument name | 9 | 1 | 3 |
| Repeat reads before the first compaction | 27 of 109 | 11 of 107 | 10 of 101 |
| Repeat reads after it | 23 of 36 | 13 of 17 | 17 of 39 |
| Repeat reads in the tasks that stopped at the call cap | 21 of 64, in 5 tasks | 16 of 81, in 8 tasks | 14 of 74, in 5 tasks |

- **Most reads without a clean range give only the file path,** and the tool returns lines 1 to 150, mostly imports. P2's prompt asks for both line numbers every time, and the rule was skipped in a quarter of reads.
- **A corrupted argument name is dropped by the tool,** so the read starts at line 1. The name arrives as start_line with a trailing quote. fastapi_14459, which no arm has solved, had 5 of P2's 9.
- **read_file returns the text without line numbers.** In rich_3676 the agent read six ranges of one file looking for one class definition: "I'm confused. Let me read rich/traceback.py from line 170 to 200 again."
- **Repeat reads gather in the runs that run out of calls.** In P2's five call-cap runs, 21 of 140 counted calls re-read lines the agent had already been shown.

**What changes.** This is one idea in two edits:
- `read_file` comes out of the tool list. run_command, edit_file, write_file, get_status and submit_patch stay.
- The prompt's reading step now says: read code with run_command, number every line with cat -n and cut out only the range you need, at most 60 lines. Choose the range from the line numbers the search showed. One command can print two such ranges, from one file or two.
- The line saying where read_file works drops read_file.
- Nothing else changes. The prompt is 2,972 characters, against P2's 2,828.

**Why this form:**
- **A one-string argument can't lose or corrupt an argument name.** That is the same reason the heredoc replaced edit_file for longer edits (digest, 747923).
- **Numbered output takes the agent from a search hit straight to the exact lines.**
- **Two ranges per command** is the "fewer calls per step" idea left open in section 5.
- **cat -n, not nl:** nl skips blank lines by default, so its numbers wouldn't match the search's.
- **60 lines, not 80:** run_command cuts output at 5,000 characters, and numbered lines are longer.

**Risks:**
- **The model may still call read_file.** An undeclared tool returns an error and costs no call, but it does cost a model turn's time.
- **Some ranges may come out without numbers,** if the agent prints a plain range.
- **Contexts grow a little.** Numbering adds about 7 characters per line, so compaction may come slightly sooner.
- **It compiles with the scorer's compiler** (`tools/compile_check.py`, 2026-11-16): one LlmAgent with the five tools.

**Reading, written before the result.** One swing run against P2's 14:

| R1 against P2's 14 | Reading |
| :--- | :--- |
| 16 or more, with every check passing | A lead. Run R1 and P2 again |
| 15, with every check passing | Weak. One more run if quota allows |
| 14, with the mechanism checks passing | Level. It keeps leaderboard draws as a dark horse, and gets no more GPU runs |
| 13 or fewer, or a mechanism check failing | Drop |
| Time check failing at any score | Not safe for the 12-hour limit as built |

**Mechanism checks.** `tools/read_waste.py` is extended to count run_command reads before the run is read.
- Read calls per task, read_file and run_command range prints together, at least 25% below P2's 7.6.
- At least 75% of range prints are numbered.
- Repeat reads no more than half of P2's 50.
- On average, at most 1 call per task to the removed read_file.
- Median first-edit call no later than P2's 13.
- Compactions per task no more than 0.25 above P2's 0.95.

The time check and the no-break check are those in 3.3.

**Its leaderboard draw comes before its local run,** by your decision of 2026-11-16. That puts it on the same footing as C8G's first draw. It compiles with the scorer's compiler, and its one plausible break, calls to the removed read_file, costs time but no calls. The reading for the draw is in appendix C.

### 2.6 Q1: do skill scripts run on the scorer?

**Built on 2026-11-17.** Hash `3f352856d7c6`.

**Why ask:**
- D3 was our best dev result, 13 of 30 against B's 10. On the leaderboard it drew 8, like everything else.
- D3's toolkit got into the sandbox through a skill script, which a one-call installer agent ran.
- One team reports that a bundle working only through a skill script scores 0.00 on the scorer, while it works locally (forum scan of 2026-11-15, section 3, topic 758547).
- If skill scripts don't run there, D3's draws measured its coder without its toolkit, and the toolkit has never been tested on the leaderboard.

**What changes from D3.** Everything else is D3 byte for byte, from experiment 02's `bundles/d3-toolkit/submission/`: 36 calls, 7 minutes, the same coder, toolkit and installer sampling.
- The installer gets `submit_patch` as its one tool, next to the toolkit skill.
- The installer's prompt now reads: call the install script once. If its result contains TOOLKIT READY, reply done. Otherwise call submit_patch once, then reply stop.

**Why the installer and not the coder.**
- **The harness ends the task by itself.** Once submit_patch has run, the next plain-text reply ends the task (`swegemma/harness/agent_runner.py`, around line 855). The graded patch is the one captured at that submit, here an empty one, so the coder never starts.
- **It doesn't depend on the coder obeying a first-step rule.** Such rules were skipped in 11 of 16 tasks in a public test (747923).

**It compiles with the scorer's compiler** (`tools/compile_check.py`, 2026-11-17). The tree is D3's: a SequentialAgent with the installer, holding the skill toolset and submit_patch, and the coder with its six tools.

**One limit.** If the scorer ran skill scripts somewhere other than the task's sandbox, with its own copy of the repository, the install could report READY while the coder's sandbox lacked the toolkit. That seems unlikely, and the probe wouldn't catch it.

**Its notebook is human-readable.** `make_probe_submit_notebook.py` writes every file, Python included, in its own `%%writefile` cell as plain text. D3's notebook had written its Python files as base64. Run locally under a real Jupyter kernel on 2026-11-17, it reproduced the bundle's hash exactly.

**Reading, written before the result:** in 4.4.

**The result: 6 of 58 (appendix C). Skill scripts run on the scorer.** Without them every task would have ended with an empty patch and scored 0.00.

### 2.7 S1: the conductor

**Built on 2026-11-18.** Hash `d628c5757621`. It takes the Wed 18 slot in place of BF5 if its 3-task shakedown passes (4.2).

**Why now.** It is the one untried idea with outside evidence: +5 of 112 in a matched public test, with half the time-cap stops (`subagent-review.md`, 5.1). R1 cut repeat reads without a gain (3.4), which weakens one of S1's two arguments. The other remains: the sub-agent keeps the issue and its own reasoning to the end, which compaction drops.

**The design** follows `subagent-review.md` section 7:

```
conductor   tools: solve (agent_tool, skip_summarization false), get_status, submit_patch
  solve     P2's six tools
```

- **The conductor** calls `solve` with the request Fix the issue, then calls get_status. If a patch was submitted, it replies done, which ends the task. Otherwise, with 3 or more calls left, it calls `solve` once more, telling it the earlier edits are in the tree. Then it calls submit_patch itself and replies done. Output 512 tokens, thinking budget 128.
- **`solve`** is P2's prompt with three changes: the environment rules it won't see in the harness's first message (search only /workspace, the 240 s command timeout, and how to resume from earlier edits); a finish line that ends its part rather than the task; and the issue at the end, through `{problem_description}`. Output guard 4,096, the rest of P2's sampling unchanged.
- **Budgets:** P2's 28 calls and 8 minutes, shared. `max_turns` 120 instead of 80, because the sub-agent's model calls count as turns.

**Two changes from the review's design:**
- The conductor has get_status, which is free. It tells the conductor for certain whether a patch was submitted and how many calls remain, instead of leaving it to the solver's last sentence.
- The second `solve` call needs 3 or more calls left. A solver restarted at the call cap can't edit, and would only spend time.

**Checked in the harness code** (swegemma 0.2.11, google-adk 1.36.1):
- The solver's submit_patch sets the same `submitted_patch` the grader reads (`tools/execution.py`).
- Its tool calls go through the same budget gate, so they count against the shared 28 (`tools/base.py`).
- It gets session state, which holds `problem_description` (`agent_tool.py`).
- It runs without the App's compaction config, and with the parent's plugins, so its calls reach the traces (`agent_tool.py`, `agent_runner.py`).
- The task ends when the conductor's plain-text reply follows a submitted patch (`agent_runner.py`, around line 855).

**It compiles with the scorer's compiler** (`tools/compile_check.py`, 2026-11-18). The tree shows the conductor with `solve`, get_status and submit_patch, and `solve` with P2's six tools. Its submit notebook (`make_submit_notebook.py`, now with a conductor branch) reproduced the hash locally.

**Not given to the solver:** the repository tree and any hints, which come only in the harness's first message. P2 searches before it reads, so it doesn't use the tree. Hints are rare.

**The 3-task shakedown** (`dev-set-shake-3.txt`): rich_3718, which P2 solved in 90 s; fastapi_14303, a typical solve; and fastapi_14485, which P2 lost at the call cap after a compaction. **Its reading, written before the result:**
- **Pass:** the conductor calls `solve` in all 3 tasks; each task ends cleanly after a submit, or at a cap; no context overflow or agent error; and the 2 tasks P2 solved take no more than about 30 s longer each than in P2's run. Then S1 takes the Wed 18 slot.
- **Fail:** any of these breaks. S1 is fixed or dropped, and the slot goes to the sampling filler on P2 (4.4).
- **Solves are not read** from 3 tasks.

The full swing run, read against `subagent-review.md` section 8 with K36's bands, follows on a later day. **Paused on 2026-11-18 by your decision:** some tasks taking longer is acceptable while the whole run stays inside the 12-hour limit, so the per-task time check isn't a reason to spend 3.2 h of quota now.

**The shakedown's result** (2026-11-18, v1, 17.5 minutes of kernel time, vLLM start-up 363 s, about 0.6 h of quota; records in `runs/s1-conductor-shake/`):

| Task | S1 | P2 | Range in our other arms |
| :--- | :--- | :--- | :--- |
| rich_3718 | solved, 15 calls, 204 s | solved, 14 calls, 90 s | solved by all, 94 to 156 s |
| fastapi_14303 | solved, 25 calls, 193 s | solved, 25 calls, 222 s | solved by all, 142 to 240 s |
| fastapi_14485 | **solved, 26 calls, 165 s** | lost at the call cap, 352 s | solved by C8G, K36 and R1, lost by L8 |

Times are the run records' task durations, as in 3.4.

- **Delegation: passes.** The conductor called `solve` first in all 3 tasks. It wrote its own one-line request from the issue rather than the literal Fix the issue, which does no harm.
- **Clean ending: passes.** In every task the solver submitted, said so, and handed back. The conductor called get_status and replied done, and the task ended. No second `solve` call was needed.
- **No overflow or error: passes.** The solver's prompt grew to 15,652, 14,086 and 16,103 tokens, past the 14,336-token compaction trigger, without a compaction. So the sub-agent is never compacted, as the code said. There were no agent errors and no runaways.
- **The conductor's cost** is 3 model calls per task, 2.4 to 9.6 s in all.
- **Time: fails as written on rich_3718,** +114 s against P2's run, and slower than any other arm on that task. The extra time is inside the solver, not the conductor: two long thinking turns of 48 s and 46 s (about 1,650 tokens each), and a `git show` detour. fastapi_14303 was 29 s faster than P2. Over the 3 tasks S1 averaged 188 s against P2's 221 s.
- **The solves aren't read.** fastapi_14485 was solved by 3 of our 5 other arms.


### 2.8 S2: more than one helper

**The idea, from a brainstorm on 2026-11-18.** In S1's setup, handing work to a helper costs no tool call, and a helper with no tools costs no calls at all, only model time. Every multi-agent design we ruled out (`subagent-review.md`, 5.3 and 9) lost because its extra agents spent calls before the first edit; L8 lost 3 tasks that way. Helpers that only read and think avoid that cost.

**Ideas written down:**
1. **A spec reader before the solver.** It reads the issue and lists the exact names, messages, parameters, behaviour and places the fix must reach. It targets L8's loss, the wrong fix in the right place, without L8's calls. C8G kept the issue in view without a gain, so it may do nothing.
2. **A checker after the solver.** It compares the submitted diff with the issue and replies OK, or GAP with one concrete mismatch. A GAP sends the solver back once, if 3 or more calls remain. The risk is false alarms spoiling good patches, so it may flag only mismatches with the issue's own words.
3. **A fresh second solver** when the first stops without submitting. S1 already has it.
4. **Set aside:** anything that splits the code work (a scout, a planner, a test writer). Each spends calls before the first edit.

**Built on 2026-11-18 as S2,** ideas 1 to 3 together. Hash `3cf62d5a7bb3`. It compiles with the scorer's compiler:

```
conductor   tools: spec, solve, check (agent_tools), get_status, submit_patch     output 512
  spec      no tools; writes session state spec                                   output 1,536, thinking 512
  solve     S1's solver; its prompt adds {spec?} and {check?}; writes report      output 4,096, thinking 2,048
  check     no tools; reads {problem_description}, {spec?} and {report?}          output 2,048, thinking 1,024
```

- **The helpers pass work through session state,** not through the conductor. A helper's `output_key` saves its reply to state. AgentTool forwards that state change to the conductor's session, and the next helper starts with a copy of it (google-adk 1.36.1, `agent_tool.py` and `llm_agent.py`). `{spec?}` renders empty if the spec is missing, instead of failing.
- **The conductor's steps:** spec, solve, get_status. If nothing was submitted, it runs S1's second solve. If a patch was submitted, it runs check. If check replies GAP and 3 or more calls remain, solve runs once more. Then submit_patch and done.
- **The solver's change from S1:** after submitting, its last reply is one sentence plus the final diff copied from its last git diff, so check can see the patch. Its prompt ends with the spec, under the line: use it, but the issue's own words decide. Then comes `{check?}`, empty until check has run, so on a second call the solver reads the GAP word for word from state. A first build, `577b77d93797`, had the conductor copy the GAP into its request instead; it was changed before any run, on your decision, because copying can paraphrase.
- **The run notebook** now also logs the end of each call's system prompt, so a run shows whether the spec and the report reached the next agent.

**The 5-task test** (`dev-set-hard-5.txt`), pushed on 2026-11-18 as `experiment-04-arm-s2-spec-check-hard` v1, the second GPU run that day by your decision, about 1.5 h of quota: the swing tasks our arms rarely solve. rich_3782 was solved by none of 5 runs; fastapi_14430, fastapi_14459, rich_3676 and rich_3777 by one each. It is a mechanism test: are the helpers called, does their work arrive, and what gaps show. **Its reading, written before the result:**
- **Called:** spec first in all 5 tasks, check in every task with a submitted patch, and the second solve on every GAP with 3 or more calls left.
- **Arrived:** the spec text in the solver's system prompt, the diff in check's, and on a second solve the GAP in the solver's.
- **What check says:** for each GAP, whether it names a real difference from the reference patch or a false alarm. For each OK on an unsolved task, what the patch missed.
- **What it costs:** model seconds in spec and check per task, and whether the second solve changed the patch, for better or worse.
- **Solves are noted, not read.** Five hard tasks can't show an effect.

**The 5-task result** (2026-11-18, v1, 35.5 minutes of kernel time, vLLM start-up 395 s, about 1.2 h of quota; records in `runs/s2-spec-check-hard/`):

| Task | S2 | Our 5 other runs | How it went |
| :--- | :--- | :--- | :--- |
| rich_3782 | lost, call cap, 361 s | 0 of 5 | Solver's turn ended on a tool call written as text; second solve finished and submitted; check said OK |
| fastapi_14430 | **solved**, 26 calls, 372 s | 1 of 5 | Clean run; check said OK |
| fastapi_14459 | **solved**, 27 calls, 344 s | 1 of 5 | Clean run; check said GAP, not acted on (1 call left) |
| rich_3676 | **solved**, call cap, 283 s | 1 of 5 | Solver's turn ended on a tool call written as text; second solve finished and submitted; check said OK |
| rich_3777 | lost, call cap, no patch | 1 of 5 | No edit in the first solve; its turn ended on a tool call written as text; second solve ran out of calls |

**Against the reading:**
- **Called: passes.** spec came first in all 5 tasks, solve second, and check after each of the 4 submitted patches. The GAP-driven second solve never ran: its one GAP came with 1 call left.
- **Arrived: passes.** The spec text was in the solver's system prompt, and the diff was in check's. `{check?}` rendered empty on every solver call, as it should, since no solver ran after a check.
- **What check said:** 3 OK and 1 GAP. The GAP, on fastapi_14459, was a **false alarm**: it asked for the refactoring that the issue, a pull-request description, mentions. The patch was correct and solved the task. Had a call remained, the solver would have been sent back to change a working patch. On rich_3782 check said OK to a patch that failed.
- **What spec said:** thin. Behaviour lines that restate the issue in 1 to 3 lines; names only twice (rich_3676, rich_3777); no messages; for rich_3782 just Fix syntax padding. It spent 6 to 16 s per task, mostly thinking.
- **Cost:** spec 6 to 16 s, check 8 to 29 s, the conductor 8 to 15 s, so 25 to 55 s per task in all. The mean task took 317 s against P2's 261 s on the same 5.
- **Solves, noted only:** 3 of 5, where each of our other runs solved at most 1 of these.

**Gaps found:**
1. **A tool call written as text ends the solver.** In 3 of 5 tasks the solver wrote its call as plain text (`<|tool_call>call{edit_file: ...}`), which the server doesn't parse. As a single agent, the harness answers such a turn with a nudge and P2 carries on. As a sub-agent, the turn is final and the solver returns. Only the conductor's one restart saved it, with a fresh context that had to re-read its files. It cost rich_3777 everything and very nearly rich_3676. S1's 3 easy tasks had none. This is the risk `subagent-review.md` section 8 named; 3 in 5 tasks is over its limit of 2 in 19.
2. **check's GAP can be a false alarm,** and acting on it could break a solved task. Only the call count stopped it here.
3. **spec adds little:** thin output, no exact messages, rarely names.
4. **The solver's context reached 27,372 tokens** on fastapi_14430 without compaction, about 4k short of the 32k limit with its 4,096-token output guard.

### 2.9 S3: recover from text tool calls

**Built on 2026-11-18** from S2's gaps (2.8). Hash `b24ecaa6baf3`. It compiles with the scorer's compiler: the conductor with `solve`, `check`, get_status and submit_patch; `solve` with P2's six tools; `check` with none.

**What changes from S2:**
1. **Recovery.** The solver's prompt now ends with `{report?}`, its own last message from an earlier call, under: if it holds a tool call written out as text instead of made as a real call, make that call properly now, then carry on. When a turn ends on such a call, that text is what `output_key` saved, so the restart sees the exact edit it meant to make instead of re-reading to rebuild it. On the GAP path the same slot shows its submitted diff.
2. **Up to 2 restarts** when nothing was submitted and 3 or more calls remain, instead of 1.
3. **A stricter check.** GAP only when the issue states an exact name, message text, parameter or value and the diff uses a different one or leaves it out, quoting both. How much code changes, refactoring, structure, style, tests, documentation and work described only in general terms are OK. It reads the issue and the solver's report; there is no spec now.
4. **spec is dropped.** Its output was thin (2.8).
5. **The conductor submits only if nothing was submitted.** In S2 its last submit_patch re-captured the tree, so a GAP fix that stopped half done would have replaced a good submitted patch. Now that patch stands.

**Not changed:** the solver's 4,096-token output guard, though its context reached 27k in S2.

**A risk:** a text-written call carries the model's own tool-call marker strings (`<|tool_call>`, `<|"|>`). In S3 they appear in the solver's system prompt. P2 already sees the same strings in its history after a nudge and carries on, so this is likely harmless, but the run will show it.

**The 5-task test** uses S2's tasks (`dev-set-hard-5.txt`), so the two runs can be set side by side. Pushed on 2026-11-18 as `experiment-04-arm-s3-recover-hard` v1, the third GPU run that day by your decision, about 1.2 h of quota. **Its reading, written before the result:**
- **Recovery:** in each task whose solver turn ends on a text-written call, the restart's first call is that same call, made properly.
- **Restarts:** at most 2 per task, each only with 3 or more calls left.
- **check:** every GAP quotes an exact item from the issue. A GAP on anything else is a false alarm; any false alarm means check is dropped.
- **No good patch replaced:** where the solver submitted, the graded patch is the solver's last submit.
- **Solves are noted, not read.**

**The 5-task result** (2026-11-18, v1, 33.4 minutes of kernel time, vLLM start-up 396 s, about 1.1 h of quota; records in `runs/s3-recover-hard/`):

| Task | S3 | S2 | How S3 went |
| :--- | :--- | :--- | :--- |
| rich_3782 | lost, call cap, 377 s | lost | Text-written edit_file call at solver call 25; the restart remade that edit at its 4th call and submitted; check OK |
| fastapi_14430 | **solved**, 25 calls, 218 s | solved | Clean; check OK |
| fastapi_14459 | **solved**, 27 calls, 375 s | solved | Clean; check OK. Solver context reached 28,428 tokens |
| rich_3676 | **solved**, call cap, 292 s | solved | Text-written edit_file call at solver call 19; the restart remade that edit at its 2nd call, went on to the next edits and submitted; check OK |
| rich_3777 | lost, call cap, no patch | lost | 28 calls of searching and reading without an edit; it submitted an empty patch, and the conductor skipped check |

**Against the reading:**
- **Recovery: works, but not as the first call, as the reading asked.** In both tasks with a text-written call, the solver's earlier text was in the restart's prompt, and the restart remade the same edit properly: at its 2nd call in rich_3676, after a git diff, and at its 4th in rich_3782, after a git diff, a whole-file read and a search. The restart checks the tree before it trusts the text.
- **Restarts: pass.** One per task, in 2 tasks, each with calls left.
- **check: passes, and caught nothing.** 4 OK, no GAP, so no false alarm under the stricter rule. Across S2 and S3, check has answered 8 times: one false alarm and no real catch. It costs 5 to 9 s.
- **No good patch replaced: passes.** The conductor submitted nothing after the solver had.
- **Solves, noted only:** 3 of 5, the same 3 as S2.
- **Cost:** the mean task took 293 s, against S2's 317 s and P2's 261 s on these 5. The conductor added 3 to 11 s per task.

**What it shows:**
- **Text-written calls come from long multi-line edit_file calls.** All 5 cases in S2 and S3 were edit_file with a multi-line new_string, written as `call edit_file{...}` or `call,edit_file{...}`. P2's prompt already says to make longer edits through a heredoc, and the solver didn't follow it here.
- **The fix holds.** Without recovery, both tasks would have depended on a cold restart re-reading its way back; with it, the edit came back within 2 to 4 calls, and rich_3676 was solved.
- **The marker strings did no harm.** The restart read the text-written call in its prompt and made the call properly.
- **rich_3777 is a search failure,** not an agent-structure one: no edit in 28 calls in both runs.

### 2.10 S4 and T1

Built on 2026-11-20, while S3's draw was still being scored (appendix C).

**S4 is S3 with room for the solver** (the fixes are set out under S3's reading in appendix C):
- **Fix 1:** the solver's `max_output_tokens` goes from 4,096 to 3,072. Every request reserves this much of the 32,768-token context, so the prompt ceiling rises from 28,672 to 29,696. Of 863 solver replies across all our runs, the longest was 2,512 tokens.
- **Fix 2:** `include_thoughts: false` for the solver. By default the harness keeps the earlier thinking and sends it back with every call (`adk_submission/resolvers/generation.py`, `install_litellm_reasoning_patch`). With `false`, thought parts are removed before they enter the history, and the model still thinks within its 2,048 budget, since a positive budget keeps thinking on. On our runs that is about 20 to 28% of the context.
- **Everything else is S3 byte for byte,** including the conductor, check and the restarts. It compiles with the scorer's compiler, with the solver at 3,072 tokens and `include_thoughts: false`.

**T1 is P2 with temperature 1.0 and `top_k` 64.** ADK forwards `top_k` to the server, and the scorer puts no limit on sampling fields. The compiled config shows `top_k` as 64.0, because the config type stores it as a float; the T1 run will show whether the server accepts it.

**The runs, about 6.5 h of the week's last 11 h of quota, which reset at midnight UTC on 2026-11-20:**
- **Run A:** S4 on the 19-task swing set, pushed 04:33 UTC as `experiment-04-arm-s4-room-swing` v1. The swing set already holds all five hard tasks. rich_3782 stays in, so the run compares with P2's 14 of 19 and every other arm's swing score.
- **Run B:** T1 on the swing set, after A.
- **Spare, about 4.5 h:** one more swing run chosen after A. S4 with fix 1 alone if fix 2 seems to hurt; otherwise a second S4 draw.

**Run A's reading, written before the result:**
- **Fixes working:** the solver's prompts carry no earlier thinking; on the tasks shared with S3's hard run the context grows about a quarter more slowly per call; no refused requests.
- **Against P2's 14 of 19:** 15 or more a gain, 13 or 14 level, 12 or fewer a loss.
- **Time check:** no more tasks near the 8-minute cap than in P2's runs.
- **If fix 2 hurts,** shown by lost solves or repeat reads from a lost plan, the spare run tests fix 1 alone.

**Run A's result** (2026-11-20, v1, 116 minutes of kernel time, vLLM start-up 359 s, about 3.9 h of quota; records in `runs/s4-room-swing/`): **7 of 19, a clear loss against P2's 14.**
- **Time:** 4 tasks stopped at the 8-minute cap (P2: 0), and the mean agent time was 340 s (P2: 244 s). Model time per call rose to 9.6 s (P2: 8.3 s).
- **Fix 2 shrinks the context as planned:** it grew 277 to 912 tokens per solver call, mostly 300 to 600, against S3's 557 to 915. No request was refused. fastapi_14349 peaked at 29,043 tokens, which S3's ceiling would have refused, so fix 1 was needed there.
- **But without its earlier thinking the solver loops.** 6 of 19 tasks repeated the same call with the same arguments 3 or more times in a row:
  - fastapi_14485 made 66 write_file calls, 62 of them in a row, each missing the file path and each refused with the same error, until the time ran out;
  - fastapi_14430 repeated one call 13 times, and fastapi_14349 read the same first 150 lines of one file 18 times;
  - fastapi_14458, fastapi_14356 and rich_4077 repeated calls 3 or 4 times.
  - The errors and the earlier results stay in the history; only the reasoning about them is gone, so the solver sees its own bare calls and repeats them.
- **Or it thinks much longer:** requests_7427 made only 9 calls in 496 s, 49 s each, about 5,500 characters of thinking per call, as if working the problem out again from scratch every turn.
- **Reading:** fix 2 fails. The solver needs its own reasoning to notice that it is repeating itself. Fix 1 alone is harmless. S4's leaderboard draw (ref `58597531`) is expected to be low for this reason as well as S3's.
- **S4's result: Notebook Timeout, no score** (seen 2026-11-21). The whole scoring run passed the 12-hour limit. Run A's own time check had already flagged this, after S4 was submitted: projected 12.08 h for 120 tasks, band red, with 26% of tasks at the 8-minute cap. Every other arm projects 8.8 to 10.4 h. The loops fix 2 causes cost time as well as solves.
- **For your timing idea:** time ran out in 4 of S4's tasks, but because of these loops and long thinking turns, which S4 adds. In S1's and S3's local runs no task came near the cap.

**Run C: S3 with fix 1 only** (`bundles/s3-cap3072/`, hash `2cac737e13f7`), the solver at `max_output_tokens` 3,072 with its earlier thinking kept; everything else S3 byte for byte. Pushed 16:15 UTC on 2026-11-20 as `experiment-04-arm-s3-cap3072-swing` v1, about 3.5 h of quota, chosen over T1's run. S1 and S3 were never run on all 19 tasks, so this is the team setup's first full local test.

**Run C's reading, written before the result,** against P2's 14 of 19:
- **13 or more:** the team setup holds up locally, so its two leaderboard draws of 5 come from something the local test doesn't reproduce, such as scorer speed or the hidden tasks. The local test can't judge this design.
- **10 to 12:** weaker locally too, which explains part of the leaderboard loss.
- **9 or fewer:** clearly weaker locally. Running this test before S1's slot would have warned us.
- **Also read:** time-cap stops, repeated identical calls (S4's loop measure), refused requests, and how often a restart or check fired.

**Run C's result: 15 of 19, against P2's 14** (`runs/s3-cap3072-swing/`). Kernel 87 min (about 2.9 h of quota), vLLM start-up 365 s.
- **Per task against P2:** run C gains fastapi_14430, fastapi_14485 and rich_3777, and loses fastapi_9425 and rich_4077; both runs fail fastapi_14459 and rich_3782. Net +1, within one run's noise.
- **Time:** no time-cap stops; mean 250 s against P2's 244 s. The longest, fastapi_14459, took 491 s and ended at the call cap. If every call were 1.5 times slower, 4 tasks would pass 8 minutes in both runs; at 2 times, 10 against P2's 9. On these numbers, scorer speed would hurt both designs about equally.
- **Calls:** 648 model calls against P2's 531, at 6.9 s each against 8.3 s, because the conductor's steps are short. 9 stops at the call cap against P2's 5.
- **Room:** the largest prompt was 22,577 tokens, below S3's own 28,672 ceiling. No request was refused, and only 1 reply hit the output limit. So locally fix 1 had nothing to fix, and S3 itself would likely have scored about the same here.
- **No loops:** at most 5 identical calls in a task (fastapi_14459), against S4's 62 in a row.
- **Restarts and check:** a restart fired in 4 tasks, and 2 of those were solved (fastapi_12942, fastapi_14349). The check replied OK in all 19 tasks, including the 4 failures, so it never changed an outcome. It costs one conductor step and 3 to 25 s per task.
- **Reading:** 13 or more, so the team setup holds up locally. Its two leaderboard draws of 5 come from something this test doesn't reproduce: scorer speed (although the numbers above say it would hurt P2 equally), overflow on larger hidden-task contexts, or the hidden tasks themselves. The local test can't judge this design. This is the strongest case so far that the swing set doesn't predict the leaderboard: our best local result belongs to a design that drew 5 twice.
- **Against appendix C's rule for S3 at 5 or fewer:** the rule said fix 1 or 2 must come first, and the design comes back only after a local run with no refused requests. Run C meets that: fix 1 alone, no refused requests, no loops. Its bundle (`2cac737e13f7`) is therefore the clean leaderboard test of the overflow explanation. 8 or more means room was the loss on the hidden set. 5 or fewer means overflow wasn't the cause, and the team setup is closed for good. S4's draw can't answer this, because fix 2's loops (run A, 7 of 19) cloud it.

**Run B: T1 on the swing set** (`bundles/t1-temperature/`, hash `4ed166c0d0bb`). Pushed 18:06 UTC on 2026-11-20, running at once, with the quota left before the reset (about 85 min, about 2.9 h of quota), as `experiment-04-arm-t1-temperature-swing` v1. Chosen over a second unchanged P2 run: that would measure run-to-run noise but decide nothing, while this run decides whether T1 can have a slot at all. Local scores don't predict draws (run C), so this run can rule T1 out but can't earn it a slot.

**Run B's reading, written before the result,** against P2's 14 of 19:
- **13 or more:** no local objection. T1 may take a later slot, after run C's bundle and our own ideas.
- **11 or 12:** weaker. Run C's bundle and our own ideas come first.
- **10 or fewer:** high temperature hurts. Drop T1, with no slot.
- **Also read:** the server accepts `top_k` (no agent errors); repeated identical calls and tool calls that failed to parse, the specific risk at temperature 1.0; time-cap stops.

**Run B's result: 11 of 19, against P2's 14** (`runs/t1-temperature-swing/`). Kernel 96 min (about 3.2 h of quota), vLLM start-up 396 s.
- **Per task against P2:** T1 loses fastapi_12942, fastapi_9753, requests_7427 and rich_3676, and gains rich_3777. Net −3.
- **The server takes `top_k`:** no agent errors, and no tool call failed to parse; every model call ended in a tool call or a normal stop.
- **No loops:** at most 6 identical calls in a task (fastapi_14356), against S4's 62 in a row.
- **Time:** no time-cap stops; mean 275 s against P2's 244 s. 11 stops at the call cap against P2's 5: the sampled runs wander more and reach the call cap before finishing.
- **Reading:** 11 or 12, weaker. Run C's bundle and our own ideas come first; T1 gets no slot ahead of them. It isn't broken, just spread thinner over the same 28 calls.

**S4's submit notebook** is pushed as `experiment-04-submit-s4-room` v1 (no GPU). Its Kaggle output matches the bundle hash, so it can be submitted from any machine once S3 has scored.

**Run C's submit notebook** (bundle `2cac737e13f7`) is pushed as `experiment-04-submit-s3-cap3072` v1 (no GPU), for the Sat 21 slot once S4 has scored. Its Kaggle output, like its local run, is a zip whose SHA-256 is the bundle hash.

---

## 3. The local test

### 3.1 The set: `dev-set-swing-19.txt`

`tools/select_swing_set.py` picks it by a rule fixed before any experiment 04 run. Every public task's numbers, and the reason it is in or out, are in `reference/swing-candidates.csv`.

**Why only these tasks.** A task the agent always solves, or never solves, comes out the same for every bundle. It costs GPU time and doesn't help tell two bundles apart.

**The rule:**
- **A.** dev-30 tasks that our seven 30-task runs solved 1 to 6 times. That gives 7 tasks.
- **B.** Other public tasks that the repair record's ten-run map solved 1 to 4 times in 10, unless our sandbox already failed their reference patch. That gives 12 tasks.

**Why the map's lower band.** On the 16 dev-30 tasks that have both measures:
- the map's 0 of 10 went with our 0 or 1 of 7;
- its 1 to 2 of 10 went with our 1 to 4 of 7;
- its 3 to 8 of 10 mostly went with our 6 or 7 of 7.

Our lineage solves more of the easier tasks than the map's agent does.

| Part | Tasks |
| :--- | :--- |
| A, our runs | fastapi_9425 (4 of 7), fastapi_9753 (6), requests_7427 (6), rich_3067 (6), rich_3676 (2), rich_3777 (1), rich_3782 (1) |
| B, the map, already checked in our sandbox | fastapi_14349 (3 of 10), fastapi_14356 (3), fastapi_14459 (2), fastapi_14485 (1) |
| B, the map, **check mode first** | fastapi_11194 (2), fastapi_12942 (2), fastapi_14303 (2), fastapi_14430 (3), fastapi_14458 (3), rich_3718 (2), rich_3894 (4), rich_4077 (1) |

**Before the first agent run:** check mode, on CPU, must show the no-op patch failing and the reference patch passing on all 19 tasks. Any task that fails is dropped and recorded here, and the set keeps its rule.

**Check mode passed on 2026-11-14** (`bomera/experiment-04-arm-p2-eight-minutes-swing` v1, CPU). The no-op patch resolved 0 of 19 tasks and the reference patch 19 of 19, including the 8 tasks our sandbox had never graded. No task is dropped.

**What the set can't do:**
- It is mostly small single-file fixes, with a median of 7 changed lines, while the hidden set leans toward larger ones (digest, section 3.4).
- It tests whether an idea helps on borderline tasks. It can't show gains on large fixes.
- Experiment 03's large-fix set isn't carried over: 30 of its 37 tasks are never solved by the map's agent.
- **It may not predict the leaderboard.** No team found a local test that does. Four separate copies of the scoring setup, built by three teams, agreed with each other (30 to 41% solved) but not with the leaderboard (16%) (126079). Our own dev scores of 9 to 13 out of 30 all became 7 to 9 out of 58 (experiment 03, section 2). So a local win picks what takes leaderboard slots; it doesn't promise a leaderboard gain.

### 3.2 How much one run varies

The pass rates above give:
- about 6.5 tasks solved per run, and more for our lineage;
- an SD of about 1.8 to 2.0 tasks per run.

Same-seed reruns barely agree more than different seeds (67% against 62%, 126068), so pairing by task helps little.

| Runs per arm | SD of the difference from P2 |
| :--- | ---: |
| 1 | about 2.6 |
| 2, summed | about 3.8 |

A real gain of 3 tasks per run would show as about 6 over two summed runs.

**Cost:** about 1.6 hours of run time per run, which is 19 tasks at about 280 s each plus about 6 minutes of vLLM start-up (experiment 03, E10). Kaggle charges the 4-GPU L4 at double the run time, so each run takes about 3.2 hours of the weekly 30-hour quota. This was confirmed on 2026-11-14: 6 h 57 min of quota were gone after about 3.5 hours of run time.

### 3.3 How to read it, written before any result

**Round 1:** P2, L8 and C8G each run once on the 19 tasks. **Round 2:** the same again. That is six runs, about 10 hours of run time and about 20 hours of quota. Runs go one at a time, each after you confirm the remaining quota.

**Decision, on each arm's two runs summed against P2's two:**

| Net solves over two runs | Decision |
| :--- | :--- |
| +4 or more, with the mechanism and time checks passing | **Promote:** it takes leaderboard slots |
| +1 to +3 | **Undecided:** a third run of the arm and of P2 if quota allows. Otherwise the mechanism checks decide |
| 0 or less | **Drop** |

The +4 bar has about a 1-in-6 chance of promoting an arm with no real effect, and about a 75% chance of promoting one with a real gain of 3 per run.

**Mechanism checks:**
- **L8:** `/tmp/names.txt` is written before the first edit in at least 75% of runs. If it isn't, the fix is the template version in section 5, not a drop.
- **C8G:** every first prompt is longer than P2's by about the issue's length, no call runs to the 4,096 limit, and model time per call is no more than 15% above P2's.

**Time check, for both arms.** This guards the 12-hour limit:
- mean agent time no more than 10% above P2's on the same tasks;
- no more than 2 more runs at the 8-minute cap than P2 over the 38 task runs.

P2's projected run already came within about 25 minutes of the limit (experiment 03, section 3.1).

**After round 1 alone,** an arm that breaks something is fixed before round 2. Breaking means a patch in fewer than 16 of 19 tasks, or agent errors other than the caps.

### 3.4 Round 1 results

`tools/summarize_run.py` turns each downloaded run into `runs/NAME/outcomes.csv` and `meta.json`, and prints the numbers below.

| | P2 | L8 | C8G | K36 | R1 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Kaggle run | v2 | v1 | v1 | v1 | v1 |
| Solved, of 19 | **14** | **11** | **14** | **14** | **13** |
| Patches | 17 | 16 | 17 | 18 | 19 |
| Mean agent time | 244 s | 285 s (+17%) | 241 s (−1%) | 261 s (+7%) | 277 s (+14%) |
| Stops at the call cap (28; 36 for K36) | 5 | 12 | 8 | 5 | 7 |
| Stops at the 8-minute cap | 0 | 0 | 2 | 0 | 2 |
| Agent errors, leaving out the caps | 0 | 0 | 0 | 0 | 0 |
| Model calls | 531 | 567 | 484 | 559 | 550 |
| Model time per call | 8.28 s | 9.09 s | 8.79 s (+6%) | 8.41 s (+2%) | 9.08 s (+10%) |
| Runaway calls | 0 | 0 | 0 | 1 | 0 |
| Kernel wall time | 85 min (1.42 h) | 98 min (1.64 h) | 85 min (1.41 h) | 91 min (1.51 h) | 97 min (1.61 h) |
| Quota charged, double the wall time | 2.8 h | 3.3 h | 2.8 h | 3.0 h | 3.2 h |
| vLLM start-up | 358 s | 361 s | 382 s | 345 s | 392 s |
| Names file before the first edit | | 10 of 19 | | | |
| State line written | | | 1 of 484 calls | | |

**P2's run (2026-11-14, 08:12 to about 09:40 UTC).**
- **Time:** 85 minutes of run time, under the 1.6 hours planned, and 2.8 hours of quota:
  - 6 minutes of vLLM start-up;
  - 77 minutes of agent time, 95% of it model generation;
  - about 2 minutes of setup and grading.
- **The thinking-text logging works.** It caught all 531 calls, at 664 characters per call on average, and 663 KB of logs for the run. Model time per call was 8.28 s, against B's 8.89 s in experiment 03, so the logging costs nothing visible.
- **It solved far more than planned: 14 of 19, against about 6.5 expected.**
  - It solved 10 of the 12 tasks the map's agent solved 1 to 4 times in 10, and 4 of the 7 that our older bundles solved 1 to 6 times in 7.
  - Our line at 8 minutes is much stronger on the map's low band than the map's agent, more so than the dev-30 calibration in 3.1 suggested.
  - **What this changes:** a new arm can gain at most 5 tasks per run, on the five P2 missed (fastapi_14430, fastapi_14459, fastapi_14485, rich_3777, rich_3782). The set now mostly tests whether an arm keeps P2's 14 and wins some of those five.
  - The +4 bar over two runs is still reachable. Whether to keep the set for round 2 is decided after round 1, because changing it would break the pairing with P2's run.
- **On these tasks the call cap binds, not the time cap:** 5 of 19 runs stopped at 28 calls, and none at 8 minutes. L8 and C8S add a call to every task, so their call-cap stops are worth watching alongside the time check.

**L8's run (2026-11-14, 10:14 to about 11:55 UTC): it fails the time check and the mechanism check.**
- **Solves: 11 against P2's 14, net −3.** It lost fastapi_9425, fastapi_9753 and rich_3676, and gained none of P2's five misses. One run's difference has an SD of about 2.6 (section 3.2), so the solves alone don't settle it. The checks below do.
- **Time check, failed.** Mean agent time was 285 s, 17% above P2's 244 s; the limit is 10%. No run hit the 8-minute cap, so that half passes.
- **Mechanism check, failed.** `/tmp/names.txt` was written before the first edit in 10 of 19 tasks (53%), against the 75% required. Of the other 9:
  - in 5, the agent was still reading and searching at call 28, so it reached its first edit at the very end of the budget or not at all;
  - in 4, it edited without writing the file first, which is 21% of tasks, under the quarter that would call for the template version.
- **It ran out of calls.** 12 runs stopped at the 28-call cap, against P2's 5. Its first edit came later (median call 15, against P2's 13; at call 20 or later in 8 tasks, against 5).
  - fastapi_9425 shows it most clearly: P2 edited at call 12 and solved it; L8 searched for all 28 calls and left no patch.
  - The three lost tasks all ended at the call cap.
- **Model time per call rose 10%,** from 8.28 s to 9.09 s. Each call wrote more: 308 output tokens against 279, and 763 characters of thinking against 664. Prompts were about the same length, 8,286 tokens against 8,163.
- **No break:** 16 patches, no agent errors and no runaways.
- **GPU:** 98 minutes of run time, 3.3 hours of quota.

**What follows from L8:**
- **C8S is rebuilt without the names parts** (section 2.3), as its first condition said.
- **L8 doesn't get a round 2 as built.** With the time check failed, it can't be promoted however round 2 goes, so a second run would spend about 3.3 hours of quota to learn nothing that changes a decision.
- **The template fallback isn't worth building as it stands.** The file was skipped in only 4 tasks. Mostly the extra searching and the extra calls crowded it out, and a template would keep the same cost.
- **The lesson for every arm:** on these tasks the call cap binds, so anything that adds calls or searching before the first edit costs solves. That reopens the call budget (section 5).

**C8G's run (2026-11-14, 12:08 to 13:34 UTC): level with P2, with all its checks passing.**
- **Solves: 14, the same as P2, net 0.**
  - It won fastapi_14459 and fastapi_14485, two of P2's five misses. It is the first arm to solve any of them.
  - It lost fastapi_12942 and rich_3676.
  - With one run each, that swap is within noise.
- **Mechanism checks pass:**
  - The issue arrives. Each task's first prompt was 86 to 934 tokens longer than P2's, median 239, about the issue's length.
  - No call reached the 4,096-token guard.
  - Model time per call was 8.79 s, 6% above P2's; the limit is 15%.
- **Time check passes, at the edge:**
  - Mean agent time was 241 s against P2's 244 s.
  - 2 runs hit the 8-minute cap against P2's 0. That is the full allowance of 2 more, and the rule counts it over both rounds' 38 task runs.
  - fastapi_14430 hit the cap with only 14 calls, several of them thinking for 37 to 70 s. fastapi_14459 hit it and still solved.
- **The state line was ignored.** It appears in 1 of 484 calls. No call has a labelled field (Read:, Edited:, Last check:, Next:) in its first 500 characters, so experiment 03's hint was right. As run, C8G is P2 plus the issue repeated plus the guard. Whether a filled-in example gets the line written is exactly what C8S tests.
- **No break:** 17 patches. The run's one error is fastapi_14430's 8-minute session timeout, which is the time cap.
- **GPU:** 85 minutes of run time, 2.8 hours of quota. Round 1 used about 9.0 hours of quota in all.

**What follows from C8G:**
- **Under the proposed round-2 rule in 4.1,** 14 falls in the 12-to-15 band: no round 2. C8G and C8S get leaderboard draws instead.
- **C8S's last condition is met:** neither L8's nor C8G's run broke. C8S is ready for Sunday's slot once you approve it.
- **C8G's first leaderboard draw** (ref `58336412`) was still pending at 13:40 UTC.

**K36's run (2026-11-15, 11:14 to 12:47 UTC): level with P2. By the reading in 2.4, dropped.**
- **Solves: 14, the same as P2, net 0.**
  - It won fastapi_14430 and fastapi_14485, two of P2's five misses.
  - It lost requests_7427 and rich_3676.
- **Only one of the four changes traces to the extra calls.**
  - fastapi_14485 is a real rescue. P2 stopped at the 28-call cap; K36 solved it at call 32.
  - fastapi_14430 was solved at call 18. P2 ended at call 27 unsolved, inside its budget. So that win is run-to-run variation, not the cap.
  - Both losses ended well inside the budget, at calls 12 and 21. rich_3676 was also lost by L8 and C8G, so it is a coin-flip task.
- **The hard misses stay missed.** fastapi_14459, rich_3777 and rich_3782 ran to the 36-call cap without a fix, as they had run to 28 in P2. Five runs stopped at the cap, as in P2: these three, plus fastapi_11194 and fastapi_12942, which solved at the cap.
- **The extra calls were used, mostly on tasks P2 already solved.** 8 tasks went past call 28. Of those, only fastapi_14485 was a P2 miss that turned into a solve.
- **Time check passes.**
  - Mean agent time was 261 s, 7% above P2's 244 s; the limit is 10%.
  - No run hit the 8-minute cap.
  - At 261 s per task, the scorer's 12-hour limit (about 327 s per task) still has room.
- **No break:** 18 patches and no agent errors. One runaway call, against P2's 0.
- **GPU:** 91 minutes of run time, 3.0 hours of quota. About 12 hours of the week's 30 are now used.

**What follows from K36:**
- **Drop K36 as built.** 14 falls in 2.4's "14 or fewer" row. Raising the cap reached one more task, the one P2 lost at call 28. It did nothing for the three that run out at any budget.
- **It is safe, though.** If a later arm needs a few more calls, 36 passes the time check with room to spare.
- **The swing set's open tasks are now down to three hard ones:** fastapi_14459, rich_3777 and rich_3782. Every other task has been solved by some arm in at least one run. A new arm can only show a gain on this set by winning these three or by being steadier on the rest.

**R1's run (2026-11-17, 05:38 to about 07:15 UTC): the mechanism worked, but the solves didn't follow, and it fails the time check. By the reading in 2.5, dropped.**
- **Solves: 13 against P2's 14, net −1.**
  - It won rich_3777 and fastapi_14485. rich_3777 is one of the three hard tasks, and this is the first time any experiment 04 arm has solved it.
  - It lost fastapi_9753, rich_3676 and requests_7427.
  - requests_7427 hit the 8-minute cap at call 26, where P2 had solved it at call 22. rich_3676 is the coin-flip task that L8, C8G and K36 also lost.
- **Mechanism checks: all pass** (`tools/read_waste.py`, now counting reads made through run_command).
  - Range reads per task fell 29%, from 7.9 to 5.6. P2's count is its read_file calls plus 5 plain range prints.
  - 101 of R1's 106 range reads were numbered.
  - Repeat reads fell from 54 to 25, under half.
  - The removed read_file was never called.
  - The median first edit came at call 12.5, against P2's 13.
  - Compactions per task were 1.00, against 0.95.
  - Two ranges in one command never happened (0 of 106), so that part of the prompt was ignored.
- **Time check: failed.**
  - Mean agent time was 277 s, 14% above P2's 244 s. The limit is 10%.
  - 2 runs hit the 8-minute cap against P2's 0, which is within the allowance of 2.
- **Where the time went: each call wrote more, not read more.**
  - Prompts were shorter, 7,754 tokens per call against 8,163.
  - Output rose 11%, to 309 tokens against 279, and model time per call rose 10%, to 9.08 s against 8.28 s. L8 showed the same rise.
- **The calls saved on reading didn't go to finishing.** R1 had 7 stops at the call cap, against P2's 5.
- **No break:** 19 patches, no agent errors and no runaways.
- **GPU:** 97 minutes of run time, 3.2 hours of quota. About 14.8 of the week's hours are left, out of the 18 h 01 min before this run.

**What follows from R1:**
- **Drop R1 as built.** It lands in 2.5's "13 or fewer" row, and it fails the time check. Its leaderboard draw of 8 of 58 agrees.
- **Wasted reads are not what costs us tasks on this set.** Halving the repeat reads bought no solves.
- **That also weakens S1's case.** S1's main local target was the repeat reads after compaction, and R1 cut those from 23 to 13 for no gain. S1 still offers what R1 doesn't, keeping the issue and the agent's own reasoning in view. But its expected gain is smaller than 4.4 argued.
- **What R1 does have:** it is one of only two arms to solve a hard task. K36 had solved fastapi_14485 at call 32, and R1 solved rich_3777. One run can't tell that from chance.

---

## 4. Plan

### 4.1 Steps

1. `sh kaggle/push.sh inputs` creates `bomera/g4dac-experiment-04-inputs`. **Done 2026-11-14.**
2. `sh kaggle/push.sh check p2-eight-minutes-swing` runs check mode on CPU. Record the result in 3.1. **Passed 2026-11-14: 0 of 19 unfixed, 19 of 19 with the reference patch.**
3. Confirm the GPU quota. It reset on Friday 13 November at 23:59, and all 30 hours were left on 2026-11-14. **Use it sparingly:** round 1 alone first, about 9.5 hours of quota, and round 2 only after round 1 is read. The 4-GPU L4 is charged at double the run time (3.2). C8G is the last GPU run on 2026-11-14, by your decision; the quota resets on Friday 20 November at about 23:59 UTC.
4. Round 1, one run at a time: `sh kaggle/push.sh run p2-eight-minutes-swing`, then `l8-names-swing`, then `c8-memory-guard-swing`. **P2 pushed 2026-11-14 08:12 UTC as v2 and done in 85 minutes. L8 pushed 10:14 UTC as v1 and done in 98 minutes; it failed the time check (3.4). C8G pushed 12:08 UTC as v1 and done in 85 minutes, 14 of 19, level with P2. C8G was the last GPU run on 2026-11-14.**
5. **K36, one run on the swing set:** built 2026-11-15 after round 1, pushed 11:14 UTC as v1 (section 2.4). **Done in 91 minutes: 14 of 19, level with P2, time check passing. Dropped by 2.4's reading (3.4).**
6. Round 2, under review. L8 is out (3.4), and P2's 14 of 19 leaves an arm only 5 tasks to gain. Proposed: run C8G and P2 again only if C8G's round 1 is +2 or better (16 or more). At 12 to 15, C8G and C8S get leaderboard draws instead; at 11 or fewer, or a break, C8G is dropped and C8S isn't submitted. The quota saved goes to new arms with a bigger possible effect, each run once against P2's run. **C8G drew 14, so under this rule there is no round 2.**
7. Read each run against 3.3, here, before the next decision.
8. **R1, built 2026-11-16** (section 2.5). It compiles with the scorer's compiler, and its leaderboard draw is the Mon 16 slot. Its swing run waits for a quota check. The arms after it are in 4.4.
9. **R1's swing run** was pushed on 2026-11-17 at 05:38 UTC as `experiment-04-arm-r1-numbered-reads-swing` v1. You had 18 h 01 min of quota left. R1 is the only GPU run on 2026-11-17, by your decision, so that quota is saved for later in the week. Each hour of run time costs 2 hours of quota. A swing run has taken 85 to 98 minutes so far, about 3 h of quota, but a slower run could cost up to 6 h. S1 is built without GPU and waits for a later day. **Done in 97 minutes, 3.2 h of quota: 13 of 19, time check failed. Dropped (3.4).**
10. **Q1, the skill-script probe**, was built on 2026-11-17 for the Tue 17 slot (2.6). **Drew 6 of 58: skill scripts run.**
11. **S1, built 2026-11-18** (2.7). Its 3-task shakedown was pushed at 06:08 UTC as `experiment-04-arm-s1-conductor-shake` v1, the only GPU run planned for 2026-11-18, about 1 h of quota.

### 4.2 Leaderboard slots

There is one slot per UTC day, and an unused slot is lost. That leaves 19 slots, from 14 November to 2 December.

| Date | Slot | Status |
| :--- | :--- | :--- |
| Sat 14 | C8G, unchanged | Scored 0.12, 7 of 58 (appendix C) |
| Sun 15 | C8S, rebuilt as C8G with the template state line (section 2.3) | Rebuilt 2026-11-14 after L8 failed the time check. Submitted 2026-11-15 05:05 UTC, ref `58370043`. Scored 0.13, 8 of 58 (appendix C) |
| Mon 16 | R1, numbered reads (section 2.5) | Built 2026-11-16. Submitted 08:27 UTC before its local run, ref `58423219`. Scored 0.13, 8 of 58 (appendix C) |
| Tue 17 | Q1, the skill-script probe (section 2.6) | Built 2026-11-17. Submitted 05:43 UTC, ref `58457960`. Scored 0.10, 6 of 58 (appendix C) |
| Wed 18 | S1, the conductor (section 2.7) | BF5 was agreed on 2026-11-17, then dropped on 2026-11-18 by your decision: a public notebook's draw doesn't help win. S1's shakedown passed its mechanism checks but failed the time check as written on one task; you chose to submit it. Submitted 06:32 UTC, ref `58498230`. Scored 0.08, 5 of 58, on 2026-11-19 after about 26 h of scoring (appendix C) |
| Thu 19 | S3, recovery (section 2.9), as tested on 2026-11-18 | Agreed 2026-11-18. Submit notebook `experiment-04-submit-s3-recover` v1 pushed the same day. Submit refused at 04:45 UTC: Kaggle allows one pending submission per team, and S1 was still scoring. Submitted 05:10 UTC once S1 had scored, ref `58542571`. Scored 0.08, 5 of 58 (appendix C) |
| Fri 20 | S4 (section 2.10) | S3 drew 5, so S3's reading gave the team setup no more slots as built; you chose S4 for this slot anyway. Submitted 05:32 UTC, ref `58597531` (appendix C). **Notebook Timeout, no score**: fix 2's loops, which run A's time check flagged red (12.08 h) |
| Sat 21 | Run C's bundle, S3 with fix 1 only (`2cac737e13f7`, section 2.10) | The clean leaderboard test of overflow for the team setup. Submit notebook `experiment-04-submit-s3-cap3072` v1; S4 finished (timed out) by 05:04 UTC, so the slot is open. Run C's time check is green: 9.04 h projected, against P2's 8.91. Submitted 05:09 UTC, ref `58651464` (appendix C). Reading: 8 or more means room was the hidden-set loss; 5 or fewer closes the team setup |
| Sun 22 onwards | One per day, until 2 December | In the order of 4.4, and repeat draws of the leader otherwise |
- **C8G can take a slot before its local runs.** It has passed a GPU shakedown, and the guard only cuts runaways.
- **L8 takes no slot.** Its round-1 run failed the time check and lost 3 tasks to P2 (3.4).
- **Slots no candidate needs** go to more draws of P2 or of the leading arm, so the final pick rests on pooled means.
- **Read the leaderboard by pooled means only.** One draw is a lead, never a decision.

### 4.3 Final selection, by 2 December

The private score is the better of our two final submissions (forum topic 752220).
- Pick two bundles by pooled leaderboard mean and the local test.
- Prefer two that fail on different tasks.
- P2, or whatever beats it, is one of them.
- Both finals are 31B bundles. The small-model prize is out, by your decision of 2026-11-15.

### 4.4 Next experiments, in order

**Planned 2026-11-15 and 16,** from a review of everything the harness lets a submission change, set against what experiments 00 to 04 have tried. They are for the main prize only.

| # | Arm | Change from P2 | Target | GPU quota | State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **R1, numbered reads** | Section 2.5 | Reads that miss their range or repeat, in the runs that run out of calls | One swing run, about 3 h | **Dropped 2026-11-17.** Drew 8 of 58. Its swing run solved 13 of 19, and the time check failed, though its mechanism checks passed (3.4) |
| 2 | **S1, conductor** | P2 as an `agent_tool` sub-agent under a two-tool main agent (`subagent-review.md`, section 7) | Repeat reads after compaction, which the sub-agent never undergoes | CPU compile, a 3-task shakedown (about 1 h) and a swing run (3.2 h) | Built 2026-11-18 (2.7). Shakedown running; Wed 18 slot if it passes |
| 3 | **R1 + S1** | S1 with R1's tools and reading step in the solver | The two losses are separate, so the gains may add | About 3.2 h | Only if both pass |
| 4 | **Skill-script probe** | A copy of D3 whose coder submits an empty patch at once if the toolkit's marker file is missing | Whether skill scripts run on the scorer (forum scan of 2026-11-15, section 4.1). If they don't, D3's toolkit never ran there, and the toolkit route reopens without skills | None. One slot | Built 2026-11-17 as Q1 (2.6). Drew 6 of 58: skill scripts run, and D3's draws stand |
| 5 | **Sampling filler** | Temperature 1.0 and `top_k` 64 (DH4, revived) | Mixed public results: +3 of 129, +4 of 31, some ties | About 3 h | Only if quota is left over |
| 6 | **BF5, the public Budget-Fit V5 files** | Not built on P2. It is the most-run public bundle, byte for byte | A calibration. The census puts it at 10.0 of 58 over 10 draws, and our line at 8.5 over 11, about 2 standard errors lower. If that gap is real, our base is weaker than the public recipe | None at first. One or two leaderboard draws on spare slots | Agreed 2026-11-17, **dropped 2026-11-18** by your decision: a public notebook's draw doesn't help win, so slots go to our own ideas |

**Why BF5 goes to the leaderboard, not the swing set.**
- P2 already solves 14 of the swing set's 19 tasks, and part A of the set was picked from tasks our own line solves.
- So a swing run could show BF5 doing worse than P2, but hardly doing better.
- Leaderboard draws cost no quota, and the census already holds 10 draws to pool ours with.
- **Its reading, written before any draw.** Our draws are pooled with the census's 10.
  - If the pooled mean stays near 10, BF5 or its prompt becomes the base for a final, and the arms here move onto it.
  - If our draws sit near our line's 8.5, the census gap was the census's luck or its timing, and P2 stays the base.

**S1 gets a real test, not only a safety check.**
- `subagent-review.md` section 6 put repeat reads after compaction at about 2% of calls (experiment 02's estimate). On that basis it expected no visible gain on the swing set.
- The traces in 2.5 measure more. 53 of 92 reads after a first compaction re-read lines the agent had already seen, about 4% of all counted calls. They come late in the runs that stop at the call cap: 13 of P2's 21 call-cap repeat reads come after the compaction.
- fastapi_14485 shows it. P2 lost it at call 28 after three repeat reads following its compaction. K36 solved it at call 32.
- So S1's swing run is read against P2's 14 with K36's bands (2.4), on top of the safety checks in `subagent-review.md` section 8.

**S1's build:**
- The solver's prompt gets P2's environment rules from the harness's first message.
- Before any GPU run, `tools/compile_check.py` must show the tree: the conductor with `solve` and `submit_patch`, and the solver with P2's six tools.
- The 3-task shakedown checks that the conductor delegates, and that a stopped solver is called a second time.

**The probe's reading, written before the result:**
- **0.00:** skill scripts don't run on the scorer.
- **About 8 to 9:** they do, and D3's leaderboard draws stand as measured.
- **A score from 1 to 5:** the marker check misfired in some tasks. Read the probe's own local run before concluding anything.

**Set aside after the same review:**
- **Presence and frequency penalties:** an edit repeats the old text in its new text, so penalising repeated tokens works against correct edits and tool-call syntax.
- **`stop_sequences`:** they would cut tool calls short, and the output guard already handles runaways.
- **Removing edit_file or write_file:** edit_file failed 3 of 23 times in P2's swing run, so there is little to win.
- **`seed`:** it makes draws more repeatable, not better. Same-seed reruns agree barely more than different seeds (126068).
- **Callbacks:** none are registered for submissions (experiment 02, fact S5).
- **The 12B model, LoRA, and E4B or E2B.**

**Schedule:**
- **To Friday 20 November, 23:59 UTC,** about 18 hours of quota remain. That covers R1's swing run, S1's shakedown and swing run, and R1 + S1 if both pass: about 10 hours. The rest goes to a second run of whichever leads. Each run waits for a quota check.
- **Leaderboard:** R1 on Mon 16, then the probe on the next free slot. S1 and R1 + S1 follow as they pass, and spare slots go to repeat draws of P2 and the leader.
- **21 to 27 November:** second runs and the final candidates. Every candidate's submit notebook is pushed by 24 November, ahead of the 25 November notebook deadline (forum scan of 2026-11-15, section 4.4).

---

## 5. Ideas not yet built

**Carried over from experiment 03.** Each would be built on P2.

| Idea | What it is | Next |
| :--- | :--- | :--- |
| DH3, minimal prompt | P2's settings with about 10 lines of prompt: fewer tokens per call, and a test of whether our rules matter | The dark horse, for a third arm |
| Feedback after each step | A line in the tool output such as "if this passed, submit now" doubled correct submissions, 17 to 34 in 100, but didn't raise solves on its own (125536) | Needs a tool wrapper. Pair with L8 if L8 passes |
| Names step as a fill-in template | L8's names-and-places file written as a template with labelled blanks to fill. Templates get used where general rules get ignored (118971) | Not built. L8's file was skipped in only 4 of 19 tasks; mostly it was crowded out by extra searching and calls, and a template would keep that cost (3.4) |
| Likely places in the tool output | A short list of likely places to look, shown in the reply after a step, more than doubled how often the agent opened the right function: 103 in 140 against 47. Written as a rule in the prompt, it did nothing (125536) | Low. Finding the place isn't our bottleneck (experiment 03, E1), and exact locations gave no end-to-end gain (125797). Needs a tool wrapper |
| DH6 as a first action | The first edit by call 4, written as a named action rather than a rule. Rules about timing are ignored (125199) | Low |
| M3, rollback at the deadline | Restore the last state that compiles if time runs out mid-edit. The tree is graded as it stands when time runs out | Speculative |
| TPU capacity | Gemma 31B on TPU v5e-8 would roughly double runs per week | Not tried |
| The call budget, reopened | On the swing set the 28-call cap binds: 4 of P2's 5 misses stopped there, and none hit the time cap. L8 lost 3 tasks by spending calls. Either raise the cap, or spend fewer calls per step, such as reading two files in one command. Experiment 03 set a bigger cap aside because mean time rises toward the 12-hour limit (its section 4.1) | **Built as K36** (section 2.4). 14 of 19, level with P2; rescued 1 task that P2 lost at the cap. Dropped (3.4). Fewer calls per step is part of R1: two ranges per command (2.5) |
| S1, P2 inside a sub-agent | A main agent whose only tools are `solve` (P2 unchanged, as an `agent_tool`) and `submit_patch`. The harness doesn't compact a sub-agent, so the solver keeps the issue, the files it read and its reasoning. One outside study: +5 of 112 paired, time-cap stops 71 to 30 (126098). Reviewed in `subagent-review.md` | **Second in 4.4.** The traces show repeat reads after compaction in the runs that hit the call cap, so its swing run is now a real test as well as a safety check (4.4) |

**Dropped,** with the reasons in experiment 03's report section 4 and the digest's section 2:
- T1, lighter thinking: time isn't the lever, and a public run at thinking 512 matched its control;
- DH1, Sprint;
- DH2, DH5 and DH7, designs that split the work between agents: they tied or lost in every matched public test (`subagent-review.md`, section 5.3). The solver-only design, S1, is a separate case;
- DH4, temperature 1.0, kept only as a filler if quota is left over (4.4);
- M1, an issue-aware first stage;
- M2, a background test oracle;
- toolkit v2;
- P1b;
- LoRA.

---

## Appendix

### A. Bundles

`python3 build_bundles.py` checks each prompt against our rules and prints these hashes.

| Arm | SHA-256 | Folder |
| :--- | :--- | :--- |
| P2 | `d630add91fc9a5624e402762f51dd7bdc642c8157840656242dedf08e265d12c` | `bundles/p2-eight-minutes/submission/` |
| L8 | `aa95e0624722dc3f7c1530f89ff1b738fbb4e75b6b617eab7a6690cb5dc410f3` | `bundles/l8-names/submission/` |
| C8G | `6495d05dd379a17d54cdebcd72e7b166ae25335bf42a7b4b1509ff45bce2b1b1` | `bundles/c8-memory-guard/submission/` |
| C8S | `296dbb00bae74e6cd5b34f9a3b421f83a2922cd56b0a5a4716dd6b5c2ab5d30b` | `bundles/c8s-show/submission/` |
| K36 | `0c13dbf1b66905a9c1307f734e52d33e9982f376088ff9dba5472f2f57e1f35c` | `bundles/k36-calls/submission/` |
| R1 | `5c14fa1d5b974743bdd1603067e8478a94fa067dec36c93e011ba5085a58b05f` | `bundles/r1-numbered-reads/submission/` |
| Q1 | `3f352856d7c6766d72187fb61756c0dca5985ef6e44bb08cbd5055d142dede9a` | `bundles/q1-skill-probe/submission/` |
| S1 | `d628c575762120866645723123e1561b1928b8f9501ed9f0e05378ad43e5409f` | `bundles/s1-conductor/submission/` |
| S2 | `3cf62d5a7bb319c1632f83dab955362721521b6f1dcb2dfea7855106b0f10c67` | `bundles/s2-spec-check/submission/` |
| S3 | `b24ecaa6baf3cfcc1a1ef7e6094325e1816fedc22967468b7e21467589321bed` | `bundles/s3-recover/submission/` |
| S4 | `5e08ea55a1c972272cd73dac72ece8f8727516149dd07444d3da5562a26a54ec` | `bundles/s4-room/submission/` |
| T1 | `4ed166c0d0bb6416c68e1a64b9d1472dc7f54775ac38edec8d666a6cb97362a2` | `bundles/t1-temperature/submission/` |
| S3, fix 1 only | `2cac737e13f7cb6c27c4c960ea12af9511372dd8a749f18d678488349a0c40c9` | `bundles/s3-cap3072/submission/` |

All four submit notebooks were run locally on 2026-11-14. Each zip validated and matched its hash. C8S was rebuilt the same day (section 2.3); its first build, `289b0ef847c7`, never ran and was never submitted.

**How a submission is made:**
1. `python3 make_submit_notebook.py ARM` writes `submit-ARM.ipynb`. It refuses to finish unless the zip's SHA-256 matches the hash above.
2. `sh kaggle/push.sh submit ARM` pushes it. It runs on CPU and uses no GPU quota.
3. Check the output's hash, then run `kaggle competitions submit gemma-4-developer-agent -k bomera/experiment-04-submit-ARM -v N -f submission.zip -m DESCRIPTION`.

**Run notebooks:**
- `python3 make_run_notebook.py ARM TASK_LIST` writes `run-ARM-swing.ipynb` for a `dev-set-swing` list, or `run-ARM-ood45.ipynb` for OOD-45.
- `run-p2-eight-minutes-swing.ipynb`, `run-l8-names-swing.ipynb`, `run-c8-memory-guard-swing.ipynb`, `run-k36-calls-swing.ipynb` and `run-r1-numbered-reads-swing.ipynb` are built. The inputs dataset holds R1's bundle as of 2026-11-16.

### B. Where the scripts come from

`build_bundles.py`, `make_run_notebook.py`, `make_submit_notebook.py`, `kaggle/push.sh`, `templates/run-notebook.ipynb`, `tools/time_split.py` and `tools/paired_noise.py` are copies of experiment 03's. The changes are:
- the names now say 04;
- the arms are this experiment's;
- the disguised-set parts are removed;
- the run notebook keeps each model call's thinking text as well as its length, so the runs can show whether C8G writes its state line;
- a `dev-set-swing` list names its notebook `-swing`.

The scorer-like sandbox, the agent loop and the grading are untouched.

Two tools are new in experiment 04:
- **`tools/compile_check.py`** compiles a bundle with the scorer's `adk_submission` 0.2.13, google-adk 1.36.1 and swegemma 0.2.11, and prints the agent tree with each agent's tools. It is ported from experiment 02's `gonogo/compile_d.py`. It runs under `uv run --python 3.12` with the four harness wheels from `metric/gemma-4-developer-agent-wheelhouse`, plus litellm.
- **`tools/read_waste.py`** counts the reads that give the agent nothing new in a downloaded run's traces (2.5).
- **`make_submit_notebook.py`** gained a conductor branch on 2026-11-18 for S1, extended the same day for S3 to a list of helpers, each of which must have no tools, sub-agents or skills: the root must hold harness tools and exactly one `agent_tool`, and the single-agent checks then apply to that sub-agent. `build_bundles.py` now checks `prompts/conductor.md` and `sub_agents/solve.md` against the prompt rules too. `make_run_notebook.py` names a `dev-set-shake` list's notebook `-shake`.
- **`make_probe_submit_notebook.py`** writes Q1's submit notebook. It is ported from experiment 02's notebook maker, but every file goes in a `%%writefile` cell as readable text, with no base64 (2.6).

### C. Submission records

| Arm | Submitted | Ref | Notebook | Hash check | Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| C8G | 2026-11-14 07:53 UTC | `58336412` | [`experiment-04-submit-c8-memory-guard`](https://www.kaggle.com/code/bomera/experiment-04-submit-c8-memory-guard) v1 | Local and Kaggle output both `6495d05dd379…` | **0.12 (7 of 58)**, seen 2026-11-15 |
| C8S | 2026-11-15 05:05 UTC | `58370043` | [`experiment-04-submit-c8s-show`](https://www.kaggle.com/code/bomera/experiment-04-submit-c8s-show) v1 | Local and Kaggle output both `296dbb00bae7…` | **0.13 (8 of 58)**, seen 2026-11-16 |
| R1 | 2026-11-16 08:27 UTC | `58423219` | [`experiment-04-submit-r1-numbered-reads`](https://www.kaggle.com/code/bomera/experiment-04-submit-r1-numbered-reads) v1 | Local and Kaggle output both `5c14fa1d5b97…` | **0.13 (8 of 58)**, seen 2026-11-17 |
| Q1 | 2026-11-17 05:43 UTC | `58457960` | [`experiment-04-submit-q1-skill-probe`](https://www.kaggle.com/code/bomera/experiment-04-submit-q1-skill-probe) v1 | Local (real Jupyter kernel) and Kaggle output both `3f352856d7c6…` | **0.10 (6 of 58)**, seen 2026-11-18 |
| S1 | 2026-11-18 06:32 UTC | `58498230` | [`experiment-04-submit-s1-conductor`](https://www.kaggle.com/code/bomera/experiment-04-submit-s1-conductor) v1 | Local and Kaggle output both `d628c5757621…` | **0.08 (5 of 58)**, seen 2026-11-19 |
| S3 | 2026-11-19 05:10 UTC | `58542571` | [`experiment-04-submit-s3-recover`](https://www.kaggle.com/code/bomera/experiment-04-submit-s3-recover) v1 | Local and Kaggle output both `b24ecaa6baf3…` | **0.08 (5 of 58)**, seen 2026-11-20 |
| S4 | 2026-11-20 05:32 UTC | `58597531` | [`experiment-04-submit-s4-room`](https://www.kaggle.com/code/bomera/experiment-04-submit-s4-room) v1 | Local and Kaggle output both `5e08ea55a1c9…` | Notebook Timeout, no score |
| S3 with fix 1 (run C) | 2026-11-21 05:09 UTC | `58651464` | [`experiment-04-submit-s3-cap3072`](https://www.kaggle.com/code/bomera/experiment-04-submit-s3-cap3072) v1 | Local and Kaggle output both `2cac737e13f7…` | **0.08** (about 5 of 58), scored by 2026-11-22 10:32 UTC: the team setup is closed, as predicted |

**Reading for C8G's first draw, written before the result.** One draw varies by about 2 tasks, and our line sits at about 9.
- **13 or more:** a lead worth a second draw soon. It isn't proof.
- **7 to 12:** within the line's normal range. Its local runs decide.
- **6 or fewer, or no score:** check for a break before any further C8G slot. Look for a timeout against the 12-hour limit, or an error.

**The result: 7 of 58, in the normal range, at its low end.**
- It was scored, so it finished inside the 12-hour limit.
- Our line's draws are now 8, 9, 8, 9, 7, 13, 8, 9 and 7: a mean of 8.7, with an SD of about 1.8. One draw of 7 is about one SD below that mean, so it doesn't set C8G apart from P2.
- C8G's local run solved 14 of 19, level with P2 (3.4). The two agree: nothing shows C8G better or worse than P2.

**Reading for C8S's first draw, written before the result.** The same bands as C8G's:
- **13 or more:** a lead. A local C8S run, which logs the thinking, would show whether the state line was actually written.
- **7 to 12:** within the normal range. One draw can't tell it from C8G or P2.
- **6 or fewer, or no score:** check for a break before any further C8S slot.

**The result: 8 of 58, in the normal range.**
- It was scored, so it finished inside the 12-hour limit.
- Our line's draws are now 8, 9, 8, 9, 7, 13, 8, 9, 7 and 8: a mean of 8.6, with an SD of about 1.7. C8S sits half a task below that mean.
- C8S has no local run, so whether the filled-in state line was actually written is unknown. Its draw doesn't set it apart from C8G (7) or P2 (13, 9).
- Neither C8 variant shows a gain on the leaderboard. Keeping the issue in view stays harmless and unproven.

**Reading for R1's first draw, written before the result.** R1 is submitted before its local run (2.5), so the low band looks for a break first.
- **13 or more:** a lead. Its swing run decides whether it gets more draws.
- **7 to 12:** within the normal range. Its swing run and mechanism checks decide.
- **6 or fewer, or no score:** check for a break before any further R1 slot. The likeliest causes are the agent calling the removed read_file over and over, or unnumbered or truncated range prints. Its swing run shows both.

**The result: 8 of 58, in the normal range.**
- It was scored, so it finished inside the 12-hour limit, and nothing points to a break.
- Our line's draws are now 8, 9, 8, 9, 7, 13, 8, 9, 7, 8 and 8: a mean of 8.5, with an SD of about 1.7.
- The last three arms, C8G, C8S and R1, drew 7, 8 and 8. None of them moved the leaderboard. The board can't see a change of 1 or 2 tasks, so R1's swing run and mechanism checks decide (2.5).

**Q1's reading** was written in 4.4 before the result: 0.00 if skill scripts don't run, about 8 to 9 if they do, 1 to 5 if the marker check misfired.

**The result: 6 of 58. Skill scripts run on the scorer.**
- Had they not run, the installer would have submitted an empty patch in every task, and the score would be 0.00.
- 6 lies between the bands. It is about one SD below D3's 8 and our line's mean, so it reads as an ordinary low draw, not a misfire. The probe's local run wasn't made, so a misfire in one or two tasks can't be ruled out, but it wouldn't change the answer.
- So D3's leaderboard draw of 8 measured its toolkit installed. The toolkit route has had a fair test and stays closed. The forum's 0.00 (topic 758547) had some other cause.
- Q1 is a probe, so its 6 isn't pooled with our line's draws.

**Reading for S1's first draw, written before the result.** S1 goes in before its swing run, so the low band looks for a break first.
- **13 or more:** a lead. A second draw comes soon, and its swing run checks the time.
- **7 to 12:** within the normal range. Its swing run, against `subagent-review.md` section 8, decides whether it gets more draws.
- **6 or fewer, or no score:** check for a break before any further S1 slot. The likeliest causes are the 12-hour limit, if the solver's long thinking turns repeat across the hidden set, and context overflow in the uncompacted solver on larger fixes.

**The result: 5 of 58, in the low band.**
- It was scored, so it finished inside the 12-hour limit. The time cause is ruled out.
- It is the lowest draw of any working bundle: about 2 SD below our line's mean of 8.5 (SD 1.7). Q1's 6 shows low draws happen, but 5 points to a real loss more than to noise.
- Two causes fit, and the leaderboard can't tell them apart:
  - **Tool calls written as text.** They end the solver's turn when it runs as a helper. P2, running alone, is nudged and carries on. S1 has one restart, only with 3 or more calls left, and the restart doesn't see the earlier message. S2's hard tasks had this in 3 of 5. S3 fixes it: up to 2 restarts that see the last message, and both of S3's cases were recovered.
  - **Context overflow.** The solver is never compacted. The server runs a 32,768-token context, and every request reserves `max_output_tokens` 4,096, so a prompt past 28,672 tokens is refused. S3 reached 28,428 on fastapi_14459. A refused request should end the run with an error (not yet seen in a real run). The grader then grades the unsubmitted working-tree diff (`swegemma/harness/agent_runner.py`, the fallback after the run), so the loss is limited to fixes not yet on disk, and the restarts and check after it. S3 shares this cause. Since all 5 text-written calls seen so far were the edit itself, the first cause is the likelier one.

**Reading for S3's first draw, written before the result.** S3 differs from S1 only in the recovery and the check, so its draw tests the first cause.
- **8 or more:** recovery repairs the loss, and the team setup holds up on the hidden set. Overflow stays a risk to fix before the finals.
- **6 or 7:** unclear. No further slot goes to the team setup until overflow is ruled out locally.
- **5 or fewer, or no score:** the loss comes from what S1 and S3 share, most likely overflow. The team setup gets no more slots as built.

**Fixes for running out of room, and which band calls for each.** Measured on the 13 uncompacted solver runs of S1, S2 and S3:
- **What fills the context:** it grows 430 to 915 tokens per tool call. On fastapi_14459 (28,428 tokens) the tool outputs were about 12.5k tokens and the solver's own replies about 11k, of which about 7.5k was thinking. The sizes only add up if earlier thinking is sent back with each turn; this is inferred, not yet checked in the code.
- **Fix 1, reply limit 3,072:** lower the solver's `max_output_tokens` from 4,096 to 3,072. The ceiling rises to 29,696 tokens. Of 863 solver replies across all our runs the longest was 2,512 tokens, so none would have been cut. Behaviour shouldn't change, so it needs no GPU run.
- **Fix 2, old thinking left out:** `include_thoughts: false` for the solver. It could save about a quarter of the context on long tasks. First check in the ADK and LiteLLM code that the setting keeps thinking out of the history with this server (no GPU). Then one hard-task run to check the solver doesn't get worse without its earlier thinking.
- **Fix 3, hand-off restart:** after about 22 calls without a submit, the solver writes a note (files, lines, cause, planned edit) and stops, and the conductor restarts it from the note. It guarantees room, but first edits come at calls 18 to 23, so it would cut into solves and spend calls on re-reading. Held back.

**What follows each band of S3's draw:**
- **8 or more:** build S4, which is S3 plus fix 1, and plus fix 2 if its code check and hard-task run pass. S4 gets the next slot.
- **6 or 7:** check whether the solver overflows before any slot: run S3 plus fix 1 on the hard tasks with the largest contexts and look for refused requests. Fix 2 follows only if room is still short.
- **5 or fewer, or no score:** no more slots for the team setup as built. Overflow becomes the likeliest shared cause, so fixes 1 and 2 decide whether the design comes back at all, and only after a local run shows no refused requests.

**The result: 5 of 58, the same as S1.**
- Two draws of 5 against our line's mean of 8.5 (SD 1.7) are unlikely to both be bad luck. The team setup loses about 3 to 4 tasks per draw on the hidden set, and recovery didn't change that, so the loss comes from something S1 and S3 share.
- **Patches not being submitted can't explain it alone.** When a run ends without submit_patch, including at the 8-minute time-out, the harness grades the edits on disk (`swegemma/harness/agent_runner.py`, the fallback after the run). A task is lost only if the fix wasn't on disk yet.
- **Locally the team setup never came near the cap.** Across S1's 3 tasks and S2's and S3's 5 hard tasks, the longest took 377 s of the 480, every task stopped at the call cap or ended normally, and the only empty patch was rich_3777, which made no edit in either run.
- **Overflow isn't shown either:** no local run was refused, though S3 came within 244 tokens.
- **What the local runs miss:** we can't see the scorer's logs. If the model runs slower there, or the hidden tasks are longer, the conductor's extra turns and the solver's long thinking would push more tasks past 8 minutes before the edit lands. Run A (section 2.10) measures how close S4 comes to the cap on 19 tasks.
- **As read before the result:** the team setup gets no more slots as built. S4's local result can't bring it back by itself, since S3's local result (3 of 5 hard tasks) didn't predict its draw.

**Reading for S4's first draw, written before the result.** S4 changes only the solver's room, and no local run ever ran out of room, so the expectation is S3's 5.
- **8 or more:** room was the hidden-set loss after all, so S1 and S3 lost tasks to overflow that the local runs never showed. A second S4 draw comes next.
- **6 or 7:** not clearly different from S1's and S3's 5. No more team-setup slots without new evidence.
- **5 or fewer:** the loss isn't room. The team setup is closed for the leaderboard.

### D. Reference data

`reference/repair-record/` holds `map-pass-counts.csv` and `seal-summary.csv` from the Kaggle dataset `jasonkrijgsman/gemma4-repair-record` (writeup 126068, Apache 2.0, licence copied alongside), downloaded 2026-11-14.
