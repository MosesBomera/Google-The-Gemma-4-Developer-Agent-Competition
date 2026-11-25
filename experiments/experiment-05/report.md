# Experiment 05: Report

**Last updated:** 2026-11-25. **Started:** 2026-11-21. **Competition ends:** 2 December 2026, 23:59 UTC.

This is the one report for experiment 05. Section 1 says why it exists, section 2 lists what we go through first, section 3 is the first arm, F1, section 3A is F2, F1 with its delivery fixed, section 3B is F3, F1 with /tmp written through run_command, section 3C is F4, guidance in command output (16 of 19, the best swing draw so far, submitted 2026-11-22 as ref `58716483`, scored 0.17), section 3D is F4-32, F4 with 32 tool calls (submitted 2026-11-23 as ref `58788404`, Notebook Timeout), section 3E reviews F4's 20 traces and builds F5, F4 with the map's source section cleaned (swing 12 of 20, against F4's 17; not submitted), section 3F checks the map on OOD-45's 17 unseen projects on CPU (ranking by hits shows the file to fix first in 95 of 180 runs, F4 32; F6, F4 with that ranking, drew 15 of 20 on swing, not submitted; F7, F6 without import lines, cuts them from 586 to 19 but lands near the fix in 42 runs against 39; F7's swing drew 15 of 20, projecting 10.15 h), and section 4 sets out the evidence for each of its parts and what was held back. The appendix keeps the sources and F1's full prompt.

---

## 1. Why a new experiment

Experiment 04 ran eleven arms against P2. None moved the leaderboard, and the team setup (S1, S3) lost about 3 to 4 tasks per draw there while matching or beating P2 locally. An independent review on 2026-11-21 went over experiment 04's report, our submissions, the leaderboard, the forum, the harness code and the traces. Its findings:

- **Our 0.22 is where a team like ours is expected to land, not a wall.** On the 6,302-team board, best score rises with submission count: teams at 0.24 average 24.6 submissions, at 0.22 22.9, at 0.20 19.0. No team has a genuine 15 of 58. The top teams' configs most likely average about 10 of 58; P2 averages 11 over two draws, our line 8.5.
- **The 0.29 was an exploit.** Kaggle patched a metric bug and rescored (Ryan Holbrook, topic 760126).
- **Every decision so far was made on fastapi, rich and requests.** The hidden set comes from private repositories. Whether the model has seen the public repositories or tasks in training is not known (section 2, item C).
- **The team setup's solver never sees the harness's first message**, so it has no tree, repo name or hints. Another team reports the same leaderboard pattern for `agent_tool` designs (topic 760126).
- **P2 barely uses the repository's own tests,** although in all 129 public tasks the hidden test goes into a test file that already exists, and the harness's tree never lists test files.
- **P2 spends its calls in pairs that one command could do:** grep then read, edit then check, probe after probe (section 4).

Experiment 05 aims at **habits that carry over to a repository the agent doesn't know**: finding the code and its tests from the issue alone, and spending fewer calls per step.

---

## 2. To go through first

These come from the review of 2026-11-21. Each is to be discussed and decided before quota or slots are spent on it.

| # | Item | What the review found | Decision |
| :--- | :--- | :--- | :--- |
| A | **Reading the leaderboard** | The board shows each team's best draw. The share of teams at 0.22 or better rises from 1% (5 to 9 submissions) to 20% (40 or more). Private scores of all past submissions are already fixed, from the same scoring run. Ties go to the earlier submission (Holbrook, topic 760126) | Open: P2's 0.22 submission (ref `58224845`, 2026-11-11) as one final? |
| B | **Why the team setup loses on the leaderboard** | `agent_tool` gives the sub-agent only the conductor's `request` string and a copy of session state (google-adk 1.36.1, `agent_tool.py` lines 218 to 259). State holds only `problem_description` and `hints` (`swegemma/harness/agent_runner.py`, lines 676 to 681). The tree and repo name are only in the first message. S3's `solve.md` has no `{hints?}`. In the first 8 calls of run C, against P2's swing run: broad `/workspace` greps 17 against 3, `ls`/`find` 10 against 1, "No such file" 7 against 2 | Open. Prediction made before the result: run C's draw (ref `58651464`) lands near 5, because fix 1 doesn't touch this. 8 or more would refute it. **Result, 2026-11-22: 0.08, about 5 of 58. Prediction confirmed; the team setup is closed** |
| C | **Which local set judges the ideas** | Candidates were swing-19 (P2 14 of 19, already run), disguised-30 (dev-30 with every name changed; experiment 03's B scored the same as on the originals) and OOD-45 (44 fixes from 17 other repos, merged after Gemma 4's release, never run). **No set is known to be unseen:** nothing documents what Gemma 4 trained on. The public tasks date from 2023-07 to 2026-06 (50 of them from 2026). OOD-45's fixes post-date the release, but its repositories' older code is public | **Decided 2026-11-21: swing-19 plus httpx_3672, 20 tasks** (3.7). It reuses P2's existing run, so F1 needs one run. Whether the model has seen the public code stays an open question, not an assumption |
| D | **Hidden-set task types missing from the public set** | The harness's own instruction 1 says to "identify all requested script paths, CLI subcommands, or Python modules". None of the 129 public patches creates a file. P2's prompt says "make your best minimal fix" by call 10 and "remove anything stray in /workspace" | Open: a zero-call prompt line for issues that ask for a new module, script or command |
| E | **Thinking budget** | Our line uses 2,048 since experiment 02's B. The public configs averaging about 10 of 58 mostly use 4,096. Never isolated on top of P2. Weak case: experiment 01, at 4,096 and 7 minutes, drew 8 and 9 | Open |
| F | **Levers that aren't available** | The tree's format is fixed in the harness (`build_workspace_tree_command`, called with defaults). Compaction is harness configuration (`EvalConfig.events_compaction_config`), not settable by a submission | Closed, for the record |
| G | **The slots left** | About 11 daily slots to 2 December. The board can't separate bundles 1 to 2 tasks apart in that many draws | Open: which bundles get them, and which two are the finals. **2026-11-22's slot: F4** (ref `58716483`), queued behind run C and submitted when it scored; it scored 0.17 (about 10 of 58). **2026-11-23's slot: F4-32** (ref `58788404`), Notebook Timeout; about 8 slots left from 2026-11-25. **F5** (3E) drew 12 of 20 on swing, against F4's 17; not submitted. **F6** (3F.1) drew 15 of 20; not submitted. **2026-11-25's slot: F7** (3F.3, ref `58881520`), projected 10.15 h, submitted by your call; about 7 slots left |
| H | **The graph tools** | Looked at on 2026-11-21, kept out of F1 by your decision; to be gone through separately | Open |

**Two corrections from the review.**
- **File paths are not memory.** The review first said P2's first commands name exact files "from memory". Every path P2 named (`fastapi/openapi/utils.py`, `rich/traceback.py`, `src/requests`, and the rest) is in the tree the harness gave it.
- **"The model has seen the public tasks" is an assumption.** Nothing in the competition's documents says so. Experiment 03's renamed set scored the same as the originals, which if anything argues against memory helping.

### 2.1 Facts about the harness's tree

From `swegemma/harness/agent_runner.py` (swegemma 0.2.11):
- **Always present.** It is built for every task (line 597) and added to the first message when not empty (line 468). The pipeline's exit code is `sort`'s, which effectively never fails.
- **Built as** `find . -mindepth 1 -maxdepth 3`, hidden files and caches left out, sorted shallowest first, cut at 200 lines.
- **Test folders are never listed.** `docs`, `docs_src`, `tests`, `test_data`, `examples`, `benchmarks`, `assets`, `imgs`, `questions`, `site`, `g3doc` and `google3` are pruned below their own name. So `./tests` appears with nothing under it.
- **Deep repositories lose files first.** Sorting shallowest first means depth-3 entries are the first cut. On P2's 19 swing tasks the tree was 45 to 156 lines, 885 to 3,111 characters, so nothing was cut. We can't see the hidden repositories' sizes.
- **Not configurable** by a submission.
- **No file-finding tool exists.** The nine tools are `run_command`, `read_file`, `write_file`, `edit_file`, `submit_patch`, `get_status`, `get_code_neighbors`, `search_similar_code` and `get_code_subgraph`. Finding files means a `run_command`.

---

## 3. F1: the first command, plus fewer calls per step

**Decided 2026-11-21: one arm.** F1 is P2 with one first command that maps the code and its tests (idea 1), and four `run_command` habits from P2's traces (section 4). Nothing else changes: the same model, sampling, budgets (28 calls, 8 minutes) and tools.

### 3.1 Idea 1: one combined first command

P2's first call becomes one `run_command`, filled in with three to five exact names from the issue:

```bash
P='NAME1|NAME2|NAME3'
echo '## files by hits'; grep -rIcE $P --include='*.py' . | grep -v ':0$' | sort -t: -k2 -nr | head -10
echo '## source'; grep -rInE $P --include='*.py' . | grep -vE '(^|/)tests?/' | cut -c1-140 | head -12
echo '## tests'; grep -rInE $P --include='test_*.py' . | cut -c1-140 | head -10
```

`$P` is unquoted, so the prompt has no double quotes (3.4); each name must be a single word without spaces.

- **files by hits:** source and test files ranked by how often they use the names.
- **source:** where the names appear in library code, with line numbers, so the next call can read the right range.
- **tests:** existing test lines that use the names. They show how the project already calls this code, and the hidden test goes into one of these files.

It replaces P2's first call, so it adds no calls. Each section ends in `head`, so the command's exit code is 0 and the harness doesn't report "found nothing" as an error.

### 3.2 Why it should help P2

From P2's swing run (19 tasks, 464 counted calls; `tools/call_mix.py`):

| P2's shortcoming | Count | Section that targets it |
| :--- | :--- | :--- |
| First grep ranks files by hits, as the prompt asks | 0 of 19 | files by hits |
| Looks at the existing tests at all | 4 of 19 | tests. The harness's tree hides test files, so the agent never sees their names |
| Runs pytest after editing, as the prompt asks | 9 of 19 | tests: the module's test file is named in the output |
| Search and read calls | 291 of 464 (63%) | source: line numbers lead straight to one read |
| Greps aimed at a single file | 76 of 131 | One repo-wide search with several names |
| Greps that found nothing, often a guessed name (`get_request_body`, `get_query_params`) | 16 | Names taken from the issue, searched together |

**The case for the tests section.** In all 129 public tasks the hidden test is added to an existing test file. The dataset says the hidden set was made by the same pipeline: commits that change code and its tests together. fastapi_14430 shows what skipping them costs: P2 changed `field_annotation_is_sequence` in `fastapi/_compat/shared.py`, while the reference fix changed `serialize_sequence_value` in `fastapi/_compat/v2.py`. The existing `tests/test_compat.py` already held `test_serialize_sequence_value_with_optional_list`, which names that function. P2 never opened it.

**Why the three hard misses look the way they do.** fastapi_14459, rich_3777 and rich_3782 alternate one grep and one narrow read for nearly all 28 calls. rich_3777 read overlapping ranges around `console.py:930` four times and never edited.

### 3.3 The first command, tried on renamed repositories

Run with `tools/first_command_check.sh` on five disguised-30 snapshots (experiment 03), where the project's names are changed, with names taken only from the issue text:

| Task | P2 on the swing set | What the command showed | Characters |
| :--- | :--- | :--- | ---: |
| tessel_3777 (rich_3777) | Lost: 28 calls, never edited | Top file `tests/test_console.py`, where the hidden test goes. Its existing tests show the sibling feature's wiring: `Console(file=FakeFile(), _environ={"TTY_COMPATIBLE": "1"})`. The one source line, `console.py:951`, is where the new variable belongs | 1,052 |
| fetchkit_7427 | Solved | `utils.py:810 should_bypass_proxies`, plus the `no_proxy` test class in `tests/test_utils.py`, where the hidden test goes | 1,999 |
| quickserve_9425 | Solved | `utils.py:253 get_typed_annotation`, the exact function the fix changes. No tests matched | 991 |
| tessel_3782 | Lost | Noise: `padding` hits 10 files, with `table.py` ranked above `syntax.py` | 1,922 |
| tessel_3676 | Solved | Nothing useful: `__notes__` and `notes` only hit an emoji table | 221 |

Every output fits well under `run_command`'s 5,000-character limit. Rerun with the quote-free form of 3.1: the same files and lines, 166 to 1,944 characters.

**Where it won't help.** The command is only as good as the names. Distinctive identifiers (env vars, function or parameter names) land on the right code and its tests; vague issues ("Notes", "Syntax padding") give noise or nothing. So the prompt carries one fallback line: if a section is empty or full of unrelated hits, run the command once more with the class or module names the issue implies.

### 3.4 What changes in P2's prompt

F1's full prompt is in appendix C. Against P2's, step by step:

| Step | P2 | F1 | Section |
| :--- | :--- | :--- | :--- |
| Call 1 | `grep -rn X pkg \| head -20`, source only | The map command of 3.1, as a labelled step with the fallback line | 3.1 |
| Reading a definition | grep, then `read_file` | `grep -n -A 40 "def NAME" FILE \| head -60`, the definition with its body in one call; `read_file` with both line numbers for other code | 4.1 |
| Later searches | Often one guessed name in one file | One repo-wide grep for several names, ending in `\| head -20` | 4.4 |
| Probing behaviour | One-line `python3 -c` per question | One script in `/tmp` that answers every question, a labelled line each, run in the same command | 4.3 |
| Edit and check | Three calls asked for: edit, import check, module tests | One `run_command`: heredoc edit, then import check, then the module's tests (3.6) | 4.2 |
| Scratch files | "remove anything stray in /workspace" | Scratch files and probe scripts go in `/tmp`, not in `/workspace` | 4.5 |

**What goes:** the "also look at the existing tests" clause (the map's tests section replaces it), the separate import-check and pytest steps, and "remove anything stray".

**Unchanged:** the opening budget lines, "by call 10 you must have edited", "after call 20, no new exploration", the working-tree line, "The fix" section apart from the scratch-file line, and the finish line.

**Length and rules:** 3,635 characters, against P2's 2,828 and the 4,677 limit. It passes every check in `build_bundles.py`:
- no braces, which ADK would read as session-state variables;
- no brackets, which the model can copy as an array argument and hang vLLM's parser (753973);
- no double quotes or backticks (746336, 756051). The map expands `$P` unquoted, and the edit template uses single quotes and `'''` delimiters, which also leave `"""` docstrings in the old and new text intact;
- no "never";
- no line starting with `python3`.

**The one rule F1 breaks on purpose: literal commands.** Experiment 01 adopted "describe commands in prose, no literal examples" because, on replays, literal shell examples raised malformed tool names such as `call:grep` from 5% to 31% of calls at failure points (745143). Our own experiment 02 hit the same thing: D's prompt showed commands starting with `python3`, the model wrote `python3` as a tool name, and D lost 40 calls to restarts. F1's map and edit commands only work as literal text, so F1 uses D2's measured fix instead, which cut those restarts from 40 to 2:
- every command is introduced inline as "run_command with the command …", so no line starts with a command name (`grep`, `cd`, `python3`);
- the prompt says there is no tool named `python3`, `grep` or `cd`.

The risk is read directly in the run (3.7). P2's baseline on its swing run: 1 text-written tool call in 531 model calls, and no unknown tool names.

### 3.5 Held back from F1

- **`tests/test_issue_check.py`** (4.6): a check the agent writes as a test inside `tests/`, which the harness strips from the patch. Worked on fetchkit_7427 (it failed before the fix, like a hidden test). Held back by your decision: it costs calls, the probe script covers most of it, and experiment 03's P1 (a check written from the issue) drew 7 in one draw. It can be tested on its own if F1 works.
- **The graph tools** (item H).
- **More tool calls.** If F1 helps but tasks still stop at the 28-call cap, a higher cap is the next test. Experiment 04's K36 showed 36 calls fit inside the 12-hour limit (mean agent time +7%). F1's run records every call-cap stop for this (3.7).

### 3.6 The templates, tested

`tools/template_check.sh` runs every template the way the agent would type it, on a throwaway copy of the renamed requests snapshot (fetchkit_7427), in a uv environment with pytest and the project's dependencies. The untouched snapshot passes 207 tests. Results on 2026-11-21:

| Case | Result |
| :--- | :--- |
| Edit applies | EDIT APPLIED, then 207 passed |
| Same edit again, new text containing the old | ALREADY APPLIED, then the tests |
| Same edit again, new text not containing the old | EDIT APPLIED, then ALREADY APPLIED |
| Old text missing | NOT FOUND, exit code 1, no import check or tests run |
| Edit breaks behaviour | The failing test and its assertion come back in the same call |
| Edit breaks the import | SyntaxError, and pytest doesn't run |
| Definition read | The function with its body and line numbers, in one call |
| Probe script | Reproduced the task's real bug in one call: `notfetchkit.com` bypassed for `no_proxy=fetchkit.com` |

All cases were rerun on 2026-11-21 with the quote-free forms the prompt uses (single quotes, `'''` delimiters, unquoted `$P`), with the same results. An old text containing `"""` was not tested separately.

**A flaw found and fixed by this check.** The first version tested `s.count(old) == 1` before "already applied", the same order as P2's heredoc rule. When the new text contains the old (extending a line, adding lines after it), a repeated call applied the edit a second time and duplicated code. F1's template tests "already applied" first: the new text is present, and every occurrence of the old text sits inside it (`s.count(old) == s.count(new) * new.count(old)`).

### 3.7 The run

- **The set:** experiment 04's `dev-set-swing-19.txt` plus httpx_3672, 20 tasks, copied into this folder (experiments are self-contained).
- **The comparison:** F1's run against P2's existing swing run (`bomera/experiment-04-arm-p2-eight-minutes-swing` v2, 14 of 19, records in `experiments/experiment-04/runs/p2-eight-minutes-swing/`), on the 19 shared tasks. Same-seed reruns barely agree more than different seeds (126068), so comparing against an earlier run loses little.
- **httpx_3672 is a no-loss check.** Our earlier bundles solved it 7 of 7; it has the largest fix of the 20 (7 files, 79 lines). P2 isn't rerun on it.
- **Cost:** one run of about 85 to 100 minutes, about 3 h of quota. 30 h were available on 2026-11-21, after the reset of 2026-11-20 at about 23:59 UTC.
- **Before the GPU run:** a CPU check-mode run of the 20 tasks in this experiment's notebook (no-op patch fails, reference patch passes). No GPU quota.

**Mechanism checks, read before the solves** (agreed 2026-11-21):

| Check | P2 on the 19 | F1 must show |
| :--- | :--- | :--- |
| First counted call is the map command | 0 | At least 16 of 20 |
| Tasks whose map shows a non-empty tests section | n/a | Recorded |
| Tasks that look at tests | 4 of 19 | More than P2 |
| Tasks that run the module's tests after an edit | 9 of 19 | More than P2 |
| Edits made through the edit-and-check command | 0 of 14 heredoc edits chained | At least half of edits |
| grep immediately followed by `read_file` | 74 | Fewer than P2 |
| `python3 -c` probes (edits made through `python3 -c` not counted) | 27 | Fewer than P2 |
| Root-level scratch files in patches | 4 | At most 1 |
| Text-written tool calls, and calls to unknown tools such as `call:grep` (the literal-command risk, 3.4) | 1 text-written in 531 model calls; no unknown names | At most 3 text-written; no unknown tool names |
| Median first edit | Call 13 | No later than P2 |
| **Call-cap stops, with which tasks** | 5 | Recorded for the call-cap follow-up (3.5); no more than P2 |

**Time check:** experiment 04's: mean agent time no more than 10% above P2's 244 s, and no more than 2 more 8-minute stops than P2's 0. Both runs' times come from `tools/summarize_run.py`, the script behind the 244 s.

The mechanism checks are read with `tools/f1_checks.py` on both runs, F1's restricted to the 19 shared tasks. On P2's run it reproduces the P2 column above.

**Reading, against P2's 14 of 19** (agreed 2026-11-21):

| F1 on the 19 | Reading |
| :--- | :--- |
| 16 or more, checks passing | A lead. A leaderboard draw, and a second F1 run if quota allows |
| 15, checks passing | Weak. The mechanism checks decide whether it gets a draw |
| 14 | Level. A draw only if the mechanism checks show the habits in use |
| 13 or fewer | Drop as built, unless a mechanism check failed |
| A mechanism check failing | A template isn't being used as written. Fix the delivery, don't drop the idea |
| Unknown tool names or text-written calls above the limit | The literal commands are being mistaken for tools (3.4). Fix the delivery before any draw |
| httpx_3672 lost | Look at why before any draw: it is solved 7 of 7 by our bundles |
| Time check failing | Not safe for the 12-hour limit as built |

### 3.8 Build and run log

| Step | Result |
| :--- | :--- |
| Bundles (`python3 build_bundles.py`) | P2 copied unchanged from experiment 04, still `d630add91fc9`. F1 is P2 with only `prompts/system.md` replaced: `bcbe5a701241`. `agent.yaml` is byte-identical to P2's, agent name included, because ADK puts the name into the system instruction |
| Prompt checks | Both pass. F1 3,635 characters |
| Scorer's compiler (`tools/compile_check.py`, adk_submission 0.2.13, google-adk 1.36.1, swegemma 0.2.11) | Both validate and compile: one LlmAgent, P2's six tools, P2's sampling |
| Task list | `dev-set-swing-20.txt`: experiment 04's 19 plus httpx_3672 |
| Run notebook (`python3 make_run_notebook.py f1-map-first dev-set-swing-20.txt`) | `run-f1-map-first-swing.ipynb`, pinned to bundle `bcbe5a701241` |
| Inputs dataset (`sh kaggle/push.sh inputs`) | `bomera/g4dac-experiment-05-inputs`, private, created 2026-11-21 |
| Check mode, CPU (`sh kaggle/push.sh check f1-map-first-swing`) | `bomera/experiment-05-arm-f1-map-first-swing` v1, 2026-11-21: **passed**. No-op patch resolved 0 of 20, reference patch 20 of 20 (httpx_3672 included); bundle `bcbe5a701241`; grading 5.2 s per task. No GPU quota |
| GPU run, L4×4 (`sh kaggle/push.sh run f1-map-first-swing`) | Pushed 2026-11-21 07:46 UTC as v2, complete at 09:33. Kernel wall 6,330 s (vLLM start-up 343 s), about 3.5 h of quota. Records in `runs/f1-map-first-swing/` |

### 3.9 Result: level on solves, half the habits taken up

**Solves:** 14 of 19, the same as P2, plus httpx_3672 (15 of 20). The 14 are not the same 14:

| Task | P2 | F1 | Note |
| :--- | :--- | :--- | :--- |
| fastapi_14459 | lost | **solved** | P2 hit the call cap |
| fastapi_14485 | lost | **solved** | P2 hit the call cap |
| fastapi_9425 | solved | lost | F1 hit the call cap: 9 calls of probes (calls 18 to 26), first edit at call 27, pytest named a test file that does not exist |
| rich_3676 | solved | lost | F1 hit the call cap: 7 heredoc probes, a write_file to /tmp refused, a failed edit_file, and a second edit with no check |

**Mechanism checks** (`tools/f1_checks.py`, F1 restricted to the 19):

| Check | P2 | F1 | Must show | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| First counted call is the map command | 0 | 18 of 19 | At least 16 | Pass |
| Map with a non-empty tests section | n/a | 15 of 18 | Recorded | |
| Tasks that look at tests | 4 | 4 | More than P2 | **Fail** |
| Tasks that run the module's tests after an edit | 9 | 2 | More than P2 | **Fail**, worse |
| Edits through the edit-and-check command | 0 of 44 successful edits | 0 of 26 (1 heredoc edit in the 20, unchained) | At least half | **Fail** |
| grep then `read_file` | 74 | 61 | Fewer | Pass |
| `python3 -c` probes | 27 | 12 | Fewer | Pass on the letter only: F1 made 48 `python3 - <<` heredoc probes (P2 0) |
| Root-level scratch files in patches | 4 | 0 | At most 1 | Pass |
| Text-written calls; unknown tool names | 1 in 531; none | 0 in 495; none | At most 3; none | Pass |
| Median first successful edit | Call 13 | Call 16 | No later | **Fail** |
| Call-cap stops | 5 | 6 | No more than P2 | **Fail** by one: fastapi_11194, fastapi_12942, fastapi_9425 (lost), rich_3676 (lost), rich_3777 (lost), rich_3782 (lost) |

**Time check: fails.** Mean agent time 281 s on the 19 against P2's 234 s by the same script (`f1_checks.py`), +20%; `summarize_run.py` gives 293 s on the 20 against P2's 244 s. One 8-minute stop against P2's 0, inside the +2 allowed. Model time per call 10.6 s.

**A defect F1 introduced:** 17 `write_file` calls to /tmp, all refused (Path traversal detected), against 3 in P2. The prompt says probe scripts go in /tmp and, a line earlier, that `write_file` works only inside /workspace; the model took the first and not the second. Each refusal is a lost call, in a run where six tasks hit the cap. Both lost tasks have one.

Edits are counted only when they succeeded. The first version of `f1_checks.py` counted every `write_file` as an edit, the refused /tmp writes included, which gave F1 52 edits and a median first edit of call 9; fixed, and P2's column is unchanged by the fix.

**Reading** (3.7's table): level at 14, and the habits are only half in use, so no draw as built. The map half was taken up as written (18 of 19, and both P2 call-cap losses it turned into solves started with it). The edit half was not: the model edited with `edit_file` (43) and `write_file` (18), and pytest ran after an edit in 2 tasks instead of 9. The first edit that succeeded came later, call 16 against 13, even though the map saved a call. By the agreed rule a failing check means fix the delivery, not drop the idea. The time check also fails, so this bundle is not safe for the 12-hour limit as built.

**What the delivery fix would be** (not built, not agreed):
- Drop the /tmp instruction for probe scripts; say probes run inline in a heredoc, and that `write_file` refuses /tmp.
- Remove "For a one-line change, edit_file is fine", the line that let every edit bypass the chained check, or keep `edit_file` and attach the check instead: after any edit, one call with the import check and the module's tests.
- Cap probing: at most two probe calls before the first edit.

---

## 3A. F2: F1 with the delivery fixed

F1's map half was taken up; its edit half was not (3.9). By 3.7's rule a failing check means fix the delivery, so F2 is F1 with three changes to `prompts/system.md` and nothing else. Bundle `bundles/f2-map-check/`, hash `8f16ec49595c`; `agent.yaml`, tools and sampling are byte-identical to F1's and P2's. Prompt 3,935 characters, inside the 4,677 limit.

### 3A.1 The three changes

| F1 failure | F1's line | F2's line |
| :--- | :--- | :--- |
| 17 refused `write_file` calls to /tmp | Write one script in /tmp ... Scratch files and probe scripts go in /tmp | A probe runs inline in one call, a `python3 - <<'EOF'` heredoc. Write no probe or scratch files: write_file refuses /tmp and every path outside /workspace |
| 48 heredoc probes; both lost tasks probed for 7 to 9 calls | none | Before your first edit, make at most two probe calls |
| 0 chained edits; tests after an edit in 2 tasks; 43 `edit_file` edits | Edit and check in one call (heredoc edit chained with the tests); For a one-line change, edit_file is fine | Edit with edit_file. Right after every edit, one check call: the import check and the module's tests. The heredoc edit is kept only as the fallback when edit_file fails twice or reports a missing argument |

Also: TEST_FILE must be a test file the map's tests section listed (fastapi_9425 named a test file that doesn't exist). If the map listed none, the check ends in `python3 -m pytest -q --continue-on-collection-errors -k NAME tests`.

The edit change goes with the model's habit instead of against it: F1 showed the model edits with `edit_file` whatever the prompt offers, so F2 asks for the check as the next call rather than inside the edit.

### 3A.2 Tested before the run

On a copy of the renamed requests snapshot (fetchkit_7427), with the uv environment of 3.6:

| Case | Result |
| :--- | :--- |
| Check call after an edit, tests pass | 207 passed, exit 0 |
| Check call after an edit that breaks the import | SyntaxError from the import check, pytest not run, exit 1 |
| Fallback `-k` check with `-x` (first draft) | **Broken**: stopped on a collection error in an unrelated test file, no tests run. Dropped `-x`, added `--continue-on-collection-errors` |
| Fallback `-k` check as shipped | 26 passed, 587 deselected, 2 collection errors reported and passed over |
| Inline probe, no file | Both labelled lines printed, nothing written |
| Fallback heredoc edit | EDIT APPLIED, the one file changed |

Prompt rules pass (`build_bundles.py`); the scorer's compiler validates and compiles it (`tools/compile_check.py`, one LlmAgent, six tools).

### 3A.3 The run (checks and reading agreed 2026-11-21)

Same set and comparison as F1: `dev-set-swing-20.txt`, read on the 19 shared tasks against P2's 14 and F1's 14. About 3.5 h of quota; 26.5 h left after F1.

`tools/f1_checks.py` now also counts refused writes to /tmp, heredoc probes, probes before the first edit, and edits whose own call or next call runs pytest. Only successful edits count as edits.

| Check | P2 | F1 | F2 must show |
| :--- | :--- | :--- | :--- |
| First counted call is the map command | 0 | 18 of 19 | At least 16 |
| Edits followed by a check call | 8 of 44 | 2 of 26 | At least half |
| Tasks that run the module's tests after an edit | 9 | 2 | More than 9 |
| Refused writes to /tmp | 3 | 17 | At most 3 |
| Probes, `python3 -c` plus heredoc | 27 | 60 | Fewer than P2 |
| Median first successful edit | Call 13 | Call 16 | No later than 13 |
| Call-cap stops | 5 | 6 | No more than 5 |
| Text-written calls; unknown tool names | 1; none | 0; none | At most 3; none |
| Time | 234 s | 281 s | Within 10% of P2 (by `f1_checks.py`, same 19) |

Reading against P2's 14: the table in 3.7 applies unchanged. A pass on the checks at 14 makes F2 the candidate for a leaderboard draw, because F2's case rests on unseen repositories, which the swing set can't show.

### 3A.4 Build and run log

| Step | Result |
| :--- | :--- |
| Bundle | `bundles/f2-map-check/`, `8f16ec49595c` |
| Run notebook (`python3 make_run_notebook.py f2-map-check dev-set-swing-20.txt`) | `run-f2-map-check-swing.ipynb`, pinned to `8f16ec49595c` |
| Inputs dataset | `bomera/g4dac-experiment-05-inputs`, new version with F2, 2026-11-21 |
| Check mode, CPU | `bomera/experiment-05-arm-f2-map-check-swing` v1, 2026-11-21: **passed**. No-op patch resolved 0 of 20, reference patch 20 of 20 (httpx_3672 included); bundle `8f16ec49595c` confirmed on Kaggle. No GPU quota |
| GPU run, L4×4 (`sh kaggle/push.sh run f2-map-check-swing`) | Pushed 2026-11-21 10:11 UTC as v2, complete at 12:00. Kernel wall 6,056 s (vLLM start-up 390 s), about 3.4 h of quota. Records in `runs/f2-map-check-swing/` |


### 3A.5 Result: 13 of 19, and the edit and probe lines still not followed

**Solves:** 13 of 19 against P2's 14 and F1's 14; httpx_3672 kept (14 of 20). F2 kept F1's two gains (fastapi_14459, fastapi_14485) and won back rich_3676, but lost fastapi_11194 and fastapi_12942, which P2 and F1 both solved, and still lost fastapi_9425. Both new losses ran out of calls **without a single successful edit**: 27 calls of grep and read_file after the map (fastapi_12942 also wrote two files with write_file), against the prompt's edit by call 10.

| Check | P2 | F1 | F2 | F2 must show | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| First counted call is the map command | 0 | 18 | 19 | At least 16 | Pass |
| Edits followed by a check call | 8 of 44 | 2 of 26 | 5 of 33 | At least half | **Fail** |
| Tasks that run the module's tests after an edit | 9 | 2 | 6 | More than 9 | **Fail** |
| Refused writes to /tmp | 3 | 17 | 0 | At most 3 | Pass |
| Probes, `python3 -c` plus heredoc | 27 | 60 | 75 | Fewer than P2 | **Fail**, worse |
| Median first successful edit | 13 | 16 | 12.5 | No later than 13 | Pass |
| Call-cap stops | 5 | 6 | 7 | No more than 5 | **Fail** |
| Text-written calls; unknown tool names | 1; none | 0; none | 3; none | At most 3; none | Pass, at the limit |
| Time (`f1_checks.py`, same 19) | 234 s | 281 s | 258 s | Within 10%, 257.6 s | **Fail** by 0.8 s; two 8-minute stops against P2's 0, inside the +2 |

**What came right after a successful `edit_file`** (24 cases): another edit 9, an inline reproduce probe 8, the module's tests 3, other 4 (including `python3 reproduce_issue.py` twice). The model checks its edit with its own reproduce script, not with the project's tests, whatever the prompt asks. The probe cap was ignored too: median 2 probes before the first edit, and 64 heredoc probes in all.

**Reading** (3.7's table): 13 or fewer means drop as built, unless a mechanism check failed, and several did. But this was the delivery fix, and it fixed only the one thing that was purely mechanical (the /tmp refusals). Two prompt deliveries have now failed to move the edit-then-test habit or the probing habit. The map is the one part taken up as written, in both runs.

**Noise:** F1 and F2 differ from P2 by 0 and −1 on 19 tasks, with four or five tasks flipping each way between runs of nearly the same prompt. That is within run-to-run noise (local SD about 1.7 tasks), so the swing set can't tell these three bundles apart on solves.

No leaderboard draw for F2.

---

## 3B. F3: F1 with /tmp written through run_command

F1's 17 refused `write_file` calls were the wrong tool, not a wrong place: `read_file`, `edit_file` and `write_file` reject any path outside /workspace (`swegemma/tools/workspace.py`, lines 43 and 49), but `run_command` is a normal shell and /tmp is writable. In F1 and F2, 14 of 18 shell writes to /tmp came back ok. The scorer grades the diff of /workspace, so /tmp is the right place for scratch files.

F3 is F1 with only two lines changed, to say how to write there. Bundle `bundles/f3-tmp-shell/`, hash `0212feb4e4ad`; everything else byte-identical to F1. Prompt 3,829 characters.

| F1 | F3 |
| :--- | :--- |
| Write one script in /tmp ... and run it in the same command | ... run it in the same call: run_command with the command cat > /tmp/probe.py <<'EOF' && python3 /tmp/probe.py, then the script, then EOF. write_file refuses /tmp; write /tmp files only this way |
| Scratch files and probe scripts go in /tmp, not in /workspace | ... go in /tmp, written with run_command, not in /workspace |

The probe command has the form tested in `tools/template_check.sh` (one probe script case). Prompt rules pass; the scorer's compiler validates and compiles it.

**The question:** does F1's 15 of 20 (14 of the 19) hold once the refusals are gone? One run can't settle solves (four or five tasks flip between runs of nearly the same prompt), so the run is read mainly on three checks: refused /tmp writes near 0 against F1's 17; mean time no worse than F1's 281 s on the 19; and no new failure (unknown tool names, text-written calls above 3). F1's other checks apply for comparison.

| Step | Result |
| :--- | :--- |
| Run notebook | `run-f3-tmp-shell-swing.ipynb`, pinned to `0212feb4e4ad` |
| Inputs dataset | New version with F3, 2026-11-22 |
| Check mode, CPU | `bomera/experiment-05-arm-f3-tmp-shell-swing` v1, 2026-11-22: **passed**. No-op patch 0 of 20, reference patch 20 of 20; bundle `0212feb4e4ad` confirmed on Kaggle |
| GPU run, L4×4 | Pushed 2026-11-22 04:59 UTC as v2, complete by 06:48. Kernel wall 6,143 s, about 3.4 h of quota. Records in `runs/f3-tmp-shell-swing/` |

**Result: 12 of 19 (13 of 20 with httpx_3672, kept). F1's 15 didn't hold.**

| Check | P2 | F1 | F3 |
| :--- | :--- | :--- | :--- |
| Solved, of the 19 | 14 | 14 | **12** |
| Refused /tmp writes | 3 | 17 | **0** |
| Probes (`python3 -c`, heredoc, and `cat > /tmp` scripts) | 27 | 60 | **79** (75 `cat > /tmp` scripts, 3 `-c`, 1 heredoc) |
| Median first successful edit | Call 13 | 16 | **18.5** |
| Call-cap stops | 5 | 6 | **8** |
| Tasks that look at tests | 4 | 4 | 0 |
| Tests after an edit | 9 | 2 | 3 |
| Mean agent time on the 19 | 234 s | 281 s | 273 s |
| Map first | 0 | 18 | 19 |

Flips against F1: lost fastapi_14485, fastapi_9753 and requests_7427, all at the call cap; won back rich_3676. All seven of F3's losses on the 19 ran out of calls (8 call-cap stops, one of them solved).

**Reading:** the fix did exactly what it was for: the refused writes went from 17 to 0, and the shell route worked (75 of 81 `cat > /tmp` calls ok, no import errors locally). But the easier probe route was used far more: 79 probes against F1's 60 and P2's 27, the first edit moved later, and more tasks ran out of calls. Across F1, F2 and F3 the pattern is the same. Every prompt that spells out a convenient way to probe gets more probing, and the extra probing costs calls before the first edit. P2, which only mentions `python3 -c` in passing, probed least.

**Implication for F4:** F4 keeps a probe line (the inline heredoc). By this pattern it will probe heavily too. Dropping the probe line, or limiting it to after the first edit, is the obvious variant. Not changed; for discussion.

---

## 3C. F4: guidance in command output

Built from section 6 of `instruction-catalog.md`. The catalog's finding is that the model follows format and place, ignores timing and judgement in the prompt, and acts on one-line messages in tool results (758063). F4 is F2 with every idea from that section. Bundle `bundles/f4-tool-output/`, hash `4735ec80d993` (earlier builds: `5500cff63939` before the nearest-test section, `9214076f32e4` before the probe line was removed); `agent.yaml`, tools and sampling byte-identical to P2's. Prompt 4,401 characters.

| Catalog idea | F4's change |
| :--- | :--- |
| 1. Guidance in the map's output | The map ends with `echo '## next: read the top source hit with grep -n -A 40, make your edit by call 10, then run the check command with a test file listed above.'` The edit-by-call-10 timing now arrives as tool output, not as a prompt rule |
| 2. Message E in the check's output | The check prints `CHECK_EXIT`, the test tail and `git diff --stat`. After a pass it prints "Check passed. If every change the issue asks for is in the diff, call submit_patch now; if something is missing, fix it first." (758063's message E). After a failure it prints "Check failed: fix the error above, then run this check again." |
| 3. FIRST ACTION line | The prompt's first line: "FIRST ACTION: your very first tool call must be run_command with the map command below." |
| 4. No timing rules | Removed: get_status around calls 10 and 20, edit by call 10, no exploration after call 20, at most two probes |
| 5. Probes import the repo on private repos | First built as an inline heredoc probe line with `PYTHONPATH`. **Removed 2026-11-22** after F3 (3B): every prompt that spelled out a probe route got more probing (F1 60, F2 75, F3 79, against P2's 27), later first edits and more call-cap stops. Only "Write no scratch files; write_file refuses /tmp" stays, the line that took refused writes from 17 to 0 in F2. The check command keeps `PYTHONPATH` |
| 7. Show the nearest existing test (added 2026-11-22, after the catalog's follow-up: phrases steer attention, so use them to deliver information). Hidden tests go into existing test files (129 of 129), and about half of wrong fixes guess a name, message or behaviour (124875) | A `## nearest test` map section: in the test file with most hits, the first test whose name contains a searched name, or else the area from 8 lines above the first hit after the first test; prints its path and 31 lines. The text under the map says the hidden tests will look like it, and TEST_FILE becomes that file. `exec </dev/null` first, so an empty result can't hang |
| 6. pytest failures visible | The import check and pytest run in one subshell into `/tmp/t.log`; the exit code is captured before `tail`, so `CHECK_EXIT` is the tests' own. A broken import shows its own error, not a stale log |

Kept from F2: the map's search sections, `edit_file` then the check, TEST_FILE from the map with the `-k` fallback, the heredoc editor as the fallback when `edit_file` fails twice.

**Tested before the run**, on a copy of the renamed requests snapshot (fetchkit_7427):

| Case | Result |
| :--- | :--- |
| Map | Sections as before, then the next line |
| Check after a good edit | CHECK_EXIT=0, 207 passed, diff stat, the conditional submit line |
| Check after an edit that breaks behaviour | CHECK_EXIT=1, the failing test, "Check failed …" |
| Check after an edit that breaks the import | CHECK_EXIT=1, the SyntaxError, "Check failed …" |
| First draft: message E printed after every check | **Changed**: in 758063 it followed a pass; telling the model to submit after a failure could cost tasks. Now conditional on the exit code |
| `-k` fallback | 26 passed, but exit 1 from two collection errors in an unrelated file. The prompt says to judge by the counts |
| Inline probe with `PYTHONPATH` | Imports the snapshot's own package from `src/` |
| Nearest test, first draft | **Two bugs**: `head` with two files adds header lines and shifted every line number, and an empty result made `head` fail. It also picked the test before the relevant one when a name sat in a class docstring. Reworked |
| Nearest test as shipped (exact map from the prompt) | fetchkit: `test_bypass_no_proxy_keyword`; quickserve: the response-model tests; tessel Padding: `test_expand_false`; tessel `__notes__`: a traceback theme test (right file, weak pick); no match: prints line 0, no hang |

Prompt rules pass; the scorer's compiler validates and compiles it.

**What the run is read on** (proposed 2026-11-22, revised for the nearest test and the removed probe line; not formally agreed before the run finished, so 3C.1 reads it as proposed). `tools/f1_checks.py` counts all of these, F4 restricted to the 19 shared tasks:

| Check | P2 | F2 | F3 | F4 must show |
| :--- | :--- | :--- | :--- | :--- |
| Map first | 0 | 19 | 19 | At least 16 of 19 |
| Map shows a nearest test | n/a | n/a | n/a | Recorded |
| Check run on the nearest test's file (new) | n/a | n/a | n/a | At least half of tasks with a nearest test |
| Tasks that run tests after an edit | 9 | 6 | 3 | More than 9 |
| Check passes followed by `submit_patch` within two calls | n/a | n/a | n/a | More than half of passes |
| Probes (new: the probe line is gone) | 27 | 75 | 79 | No more than about P2's 27 (35 at most) |
| Median first successful edit | 13 | 12.5 | 18.5 | No later than 13 |
| Refused /tmp writes | 3 | 0 | 0 | At most 3 |
| Call-cap stops | 5 | 7 | 8 | No more than 5 |
| Text-written calls; unknown tool names | 1; none | 3; none | 1; none | At most 3; none |
| Time | 234 s | 258 s | 273 s | Within 10% of P2, 257.6 s |

Solves are read with 3.7's table against P2's 14.

| Step | Result |
| :--- | :--- |
| Run notebook | `run-f4-tool-output-swing.ipynb`, pinned to `4735ec80d993` |
| Inputs dataset | New version with F4, 2026-11-22 |
| Check mode, CPU | v1 on the first build `5500cff63939`: **passed** (0 of 20, 20 of 20). v2 on `9214076f32e4`: **passed**. Rerun as v3 on `4735ec80d993`, 2026-11-22: **passed**. No-op patch 0 of 20, reference patch 20 of 20; bundle confirmed on Kaggle |
| GPU run, L4×4 | Pushed 2026-11-22 on `4735ec80d993`; complete (kernel 5,780 s, vLLM startup 355 s); bundle hash confirmed in the run's meta |

### 3C.1 Result

**Solves: 16 of 19, 17 of 20 with httpx_3672 kept.** That's the best swing draw of any arm, against P2's 14, run C's 15, F1's 14, F2's 13 and F3's 12. Experiment 04's other swing runs: C8 and K36 14, R1 13, L8 and T1 11, S4 7. `summarize_run.py` on the 20: 541 model calls, 9.3 s per call, 5 call-cap stops, 1 time-cap stop, no agent errors.

| Task | P2 | Run C | F1 | F2 | F3 | F4 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| fastapi_14430 | - | Y | - | - | - | **Y** (call cap, edit at 26) |
| fastapi_14459 | - | - | Y | Y | Y | **Y** (time cap) |
| fastapi_14485 | - | Y | Y | Y | - | **Y** |
| rich_3777 | - | Y | - | - | - | **Y** |
| fastapi_9425 | Y | - | - | - | - | Y (first F arm to solve it) |
| rich_3067 | Y | Y | Y | Y | Y | **-** (call cap, no edit before 28) |
| rich_3676 | Y | Y | - | Y | Y | **-** (call cap) |
| rich_3782 | - | - | - | - | - | - |

F4 and P2 both solved the other 11 tasks. Some other arms lost a few of them: F2 lost fastapi_11194 and fastapi_12942, F3 lost fastapi_9753 and requests_7427, and run C lost rich_4077. Against P2: four gains and two losses, both of them call-cap stops on rich.

**Mechanism checks** (`f1_checks.py` on the 19):

| Check | P2 | F2 | F3 | F4 | Mark | Pass? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Map first | 0 | 19 | 19 | 17 | ≥16 | Yes |
| Map shows a nearest test | n/a | n/a | n/a | 16 | Recorded | — |
| Check run on the nearest test's file | n/a | n/a | n/a | 4 of 16 | ≥8 | **No** |
| Check command run at all | n/a | 0 | 0 | 2 tasks | — | — |
| Tasks that run tests after an edit | 9 | 6 | 3 | 7 | >9 | **No** |
| Check passes followed by `submit_patch` within two calls | n/a | n/a | n/a | 1 of 1 | >half | Yes, on n = 1 |
| Probes (python3 -c plus heredoc) | 27 | 75 | 79 | 37 (24 + 13) | ≤35 | **No, narrowly** |
| Median first successful edit | 13 | 12.5 | 18.5 | 11.5 | ≤13 | Yes, but see 3E: `write_file` of scratch files counts here; the first source edit is at median 20 |
| Refused /tmp writes | 3 | 0 | 0 | 0 | ≤3 | Yes |
| Call-cap stops | 5 | 7 | 8 | 4 | ≤5 | Yes |
| Text-written calls; unknown tool names | 1; none | 3; none | 1; none | 1; none | ≤3; none | Yes |
| Time (mean agent seconds) | 234 s | 258 s | 273 s | 253 s | ≤257.6 s | Yes |
| Root-level scratch files in patches | 4 | 2 | 0 | 4 | — | Back to P2's level despite "Write no scratch files" |
| Tasks that look at tests | 4 | 4 | 0 | 8 | — | Doubled |

**Reading.** F4 passes on solves, time, call-cap stops and first edit. It fails the two marks that test its main mechanism: the check command ran in only 2 tasks and on the nearest test's file in 4 of 16. Message E fired once. So the check-command delivery isn't what moved the score. The changes that did show up are earlier edits (11.5, the earliest of any arm), fewer call-cap stops, probing back near P2's level, and twice as many tasks looking at tests. Those fit the nearest-test section and the removed probe line. They also fit the map's `## next` line, which says to edit by call 10. Which of these mattered can't be separated from one run.

**How much to trust it.** +2 over P2 on 19 tasks is inside the usual flip range: four or five tasks change between runs of nearly the same prompt. Two of the four gains are tasks only run C had solved, one is fastapi_14459, which every F arm solves, and one came from a time-cap stop. It's the best swing result so far and worth a second draw or a slot, but it doesn't yet show F4 beats P2.

**Submission prepared** (2026-11-22): `make_submit_notebook.py` (copied from experiment 04; files containing backslashes are written as raw strings) builds `submit-f4-tool-output.ipynb`. Kaggle's run of it, `bomera/experiment-05-submit-f4-tool-output` v1, produced `submission.zip` with SHA-256 `4735ec80d993`, the bundle's hash. The swing run projects 9.61 h for the hidden set, band green (P2 8.91, run C 9.04). `kaggle/submit-f4-tool-output/submit_when_free.sh` checks every 10 minutes and submits as soon as run C (58651464) stops being PENDING. Run C scored 0.08 (about 5 of 58); the watcher submitted F4 at 10:32 UTC on 2026-11-22, ref `58716483`, pending. A leaderboard score is the first real test: local results haven't predicted it (run C was 15 of 19 here and drew about 5 of 58).

**Leaderboard** (seen 2026-11-23): **0.17, about 10 of 58.** That's level with P2's two draws (13 and 9, mean 11) given a leaderboard SD of about 1.8 tasks, and well above run C and S1/S3 (5). It's the first design since P2 to draw at P2's level.

---

## 3D. F4-32: F4 with 32 tool calls

**Why.** Both of F4's swing losses against P2 (rich_3067, rich_3676) stopped at the 28-call cap, and F4 had 4 call-cap stops in all. One change, so the draw can be put down to the cap.

**What changed.** Bundle `bundles/f4-32-calls/`, hash `0515f2cba740`. Against F4, exactly two lines: `eval_config.yaml` `max_tool_calls` 28 to 32, and the prompt's budget line, 28 tool calls to 32 (K36 changed both the same way). The map's edit-by-call-10 line, tools, sampling and the 8-minute cap are unchanged.

**Time.** No swing run, to save about 3.2 h of quota. F4 projects 9.61 h, band green; K36's 36 calls added 7% mean agent time, so 32 should land near 9.9 h, well short of S4's 12.08 h timeout.

**Expectation.** Probably level with F4. K36 tied P2 on swing and rescued 1 task; the hardest tasks run out of calls at any budget (call-cap-binds memory). Read the draw pooled with F4's as evidence for the F4 family, not as a test of the cap alone.

**Submitted** 2026-11-23: `submit-f4-32-calls.ipynb`, Kaggle `bomera/experiment-05-submit-f4-32-calls` v1, `submission.zip` SHA-256 `0515f2cba740` (matches the bundle), ref `58788404`.

**Result (seen 2026-11-25): Notebook Timeout, no score.** The time estimate above was an inference, not a measurement, and it was wrong. Every scored bundle projected 8.8 to 9.7 h (D3, with 36 calls and the toolkit, 9.69). F4 at 9.61 is near the top of that range, so 4 more calls on F4's design were enough to pass 12 h on the hidden set. Two consequences: a cap or budget change needs its own swing run before a slot, and F4 may itself be close to the limit, which matters for choosing finals.

---

## 3E. F4's traces, and F5: the map's source section cleaned

**Why.** F4 drew 0.17 (about 10 of 58) against 17 of 20 on swing. Its 20 traces were read on 2026-11-25 for anything to fix. Counts from `tools/trace_review.py` (new) on `results/f4-tool-output-swing/results/f4-tool-output-swing-20-run/agent`.

### 3E.1 The three failures

| Task | What happened | A lever? |
| :--- | :--- | :--- |
| rich_3067 (allow `~` in URLs) | The fix is the URL regex in `rich/highlighter.py`. The model's map terms were `URL\|http`; all 12 lines of the map's source section were from `benchmarks/`. 28 calls of one-file greps and reads, then call cap with no edit | **Yes**: the map's source section (3E.3) |
| rich_3676 (`__notes__`) | Stored the notes as one string; the hidden test asserts `stacks[0].notes == ["Hello", "World"]`. Its own repro set `__notes__` to a string, so the repro agreed with the wrong fix. Never ran the existing tests. The source section had 4 lines from `examples/` and was led by `logging.py` docstrings; `traceback.py` didn't show. The nearest test was a weak pick (a theme test, 3C) | Partly: the per-file cap in 3E.3 lets `traceback.py` show; the type error is judgement |
| rich_3782 ("Syntax padding") | The whole issue is "Syntax padding. Fixes #3727", with no description. The hidden test wants padding with word wrap. The model fixed an unrelated `+ 1` in `__rich_measure__` | No: the issue doesn't say what to fix |

### 3E.2 What the solves show

- **The real first edit is late.** `f1_checks.py` counts `write_file` as an edit, so a scratch `repro.py` at call 3 counts there. Counting only `edit_file` and heredoc edits, the median first source edit on the 19 shared tasks is **20 of 28**, not 11.5. 8 of the 17 solves made their first source edit at call 20 or later (fastapi_14430, fastapi_14459 and rich_3782 at 26; rich_3777 at 25). These solves had 2 to 8 calls to spare, which fits a high swing score and a low leaderboard one: on harder hidden tasks the same habits run out of calls.
- **Wasted calls, about 15% of the run:** 40 `read_file` calls with no start line (the tool returns lines 1 to 150, mostly imports); 24 greps that found nothing, nearly all one guessed name in one file; 8 repeated reads of the same range; 4 calls with garbled arguments that silently fell back to lines 1 to 150 (httpx_3672: the line range inside the file path; fastapi_14459: a key spelled `start_line"`). The prompt already asks for both line numbers and whole-repository greps; the model doesn't follow it (instruction-channel finding, 3C). No change here yet.
- **Scratch files:** 13 of 20 tasks wrote scratch files into `/workspace` (19 `write_file` calls) despite "Write no scratch files". None of the failures came from this.

### 3E.3 The map's source section

The source section prints the first 12 non-test grep hits, in the order the files sit on disk. Its pollution on the swing run:

| Repository | Tasks | Source sections with lines from benchmarks/, examples/, docs/ or scripts/ |
| :--- | :--- | :--- |
| rich | 8 | 12 of 12 on rich_3067, rich_3718, rich_3782; 4 of 12 on rich_3676; 1 on rich_3894 |
| fastapi, requests, httpx | 12 | none |

Two of the three failures had a fully polluted section. The harness's own tree prunes the same folders (2.1), so the model has no other view of what is library code. A hidden repository with an `examples/` or `docs/` folder of Python files will do the same.

### 3E.4 F5

**What changed.** Bundle `bundles/f5-map-source/`, hash `8e4770966f5a`. Against F4, one segment of the map command's source section:

| | Source section filter |
| :--- | :--- |
| F4 | `grep -vE '(^\|/)tests?/'` |
| F5 | `grep -vE '^(./)?(tests?\|benchmarks\|examples\|docs\|docs_src\|scripts)/\|/tests?/' \| awk -F: '(n=($1==f)*n+1) && (f=$1) && n<4'` |

The first part drops top-level benchmark, example, docs and script folders (top level only, so a package's own `docs` module stays). The `awk` keeps at most 3 lines per file, so one file's docstrings can't fill the section. It is written without braces or brackets, as the prompt rules require. Everything else is byte-identical: tools, sampling, budgets (28 calls, 8 minutes), the rest of the prompt. Prompt 4,500 characters.

**Tested before the build**, the exact map from the prompt in bash and zsh (macOS awk) on the renamed snapshots:

| Snapshot | Result |
| :--- | :--- |
| tessel_3067, terms `URL\|http` | Shows `highlighter.py:101 (?P<url>(file\|https\|http…`, the line to fix. Local disk order already put library files first, so this shows the fix works, not that F4 fails locally |
| tessel_3676, `__notes__\|traceback` | `logging.py` cut from 12 lines to 3; `console.py`, `default_styles.py` and `traceback.py` now show |
| fetchkit_7427, `no_proxy` | 5 lines (`sessions.py` 2, `utils.py` 3, including `def should_bypass_proxies`), against F4's 12. The cost of the cap when few files match: the function's body lines no longer show here |
| quickserve_9753, netio_3672, tessel_3777, tessel_3782, quickserve_9425 | 12 or fewer lines, no junk folders, no errors |
| Filter on made-up paths | Drops `tests/`, `./tests/`, `benchmarks/`, `./examples/`, `src/pkg/tests/`; keeps `pkg/docs_helper.py`; 3 lines per file |

Not tested: Linux `awk` (mawk or gawk). The expression is plain POSIX awk (assignment inside a pattern, string truth); Docker wasn't running here.

**Swing run** (your call, 2026-11-25, with 16 h 29 min of weekly GPU quota left; about 3.2 h expected): `run-f5-map-source-swing.ipynb` on swing-20, pinned to `8e4770966f5a`. Inputs dataset updated with F5 the same day. Check mode skipped: the bundle's files are F4's but for one prompt line, and the run checks the bundle hash itself. Pushed as `bomera/experiment-05-arm-f5-map-source-swing` v1, running. This also tests the map on Linux awk.

**Time, before the run.** Skipping the swing run was considered first (2026-11-25): no single-agent bundle with 28 calls and 8 minutes has timed out (P2 drew twice and F4 once; F4's swing run projects 9.61 h, inside the 8.8 to 9.7 h of every scored bundle). 3D's note that F4 itself sits near the top of that range still applies. The two timeouts were S4, the team setup with fix 2's loops (62 identical calls in a row), and F4-32, with more calls. F5 adds no calls and no output beyond 12 lines. The remaining risk is a behaviour change that lengthens tasks; nothing in the change points that way.

**Expectation.** Level with F4 on fastapi-like repositories, where the section was already clean. It can only help where folders like `examples/` fill the section, and might cost a little where few files match (fetchkit). With a leaderboard SD of about 1.8 tasks, one draw can't separate it from F4 unless the hidden repositories are polluted the way rich was.

**Submission prepared** (2026-11-25): `make_submit_notebook.py` gains the arm; `submit-f5-map-source.ipynb` and `kaggle/submit-f5-map-source/kernel-metadata.json` written. Run locally (Python 3.11 with PyYAML, `/kaggle/working` redirected): submission valid, `submission.zip` SHA-256 `8e4770966f5a`, the bundle's hash. Not pushed to Kaggle and not submitted: see 3E.5.

### 3E.5 F5's swing result

Run `bomera/experiment-05-arm-f5-map-source-swing` v1, complete 2026-11-25 (kernel 5,944 s, about 3.3 h of quota; vLLM start-up 353 s); bundle hash confirmed in the run's meta; records in `runs/f5-map-source-swing/`. **12 of 20, 11 of 19**, against F4's 17 and 16: the lowest F arm but F3 (12). `summarize_run.py`: 557 model calls, 9.28 s per call, 8 call-cap stops, 1 time-cap stop, mean agent time 273.5 s (F4 253), no agent errors.

| Task | F4 | F5 | Map against F4's |
| :--- | :---: | :---: | :--- |
| rich_3067 | - | **Y** | Terms `URL\|tilde`; section clean (F4's was all `benchmarks/` and `examples/`) |
| fastapi_11194 | Y | - (call cap, no edit) | Same terms; 4 files shown, F4 2 |
| fastapi_14430 | Y | - (time cap) | Other terms; 4 files, F4 2 |
| fastapi_14459 | Y | - (call cap, no edit) | Nearly the same terms; 4 files, F4 1 |
| fastapi_14485 | Y | - (no edit) | Same terms and files; 5 lines, F4 10. F4 went straight to `dependencies/utils.py`; F5 wandered through `routing.py` |
| requests_7427 | Y | - | Same terms and files; 5 lines, F4 12. Read the whole function anyway; wrong fix (a port entry no longer matches subdomains) |
| rich_3777 | Y | - (call cap) | Identical section: run-to-run variance |

The other 13 tasks have the same outcome in both runs (rich_3676 and rich_3782 still fail).

**Mechanism checks** (`f1_checks.py`, 19 tasks): map first 18; junk lines in the source section 0 of 20 (F4: 3 tasks all junk); median first edit 9.5 (F4 11.5; first source edit by `trace_review.py` 12.5, F4 20); call-cap stops 7 (F4 4); check command run 4 times, all passed and all followed by `submit_patch`; root scratch files in patches 8 (F4 4).

**Reading.** The folder exclusion did what it was for: no junk anywhere, and rich_3067 is solved. The per-file cap is the part that changed the map on repositories that were already clean. It shortened requests_7427 and fastapi_14485 to 5 lines and spread three other fastapi maps over more files. Five of the six losses are tasks where the map changed; the sixth (rich_3777) saw an identical section. -5 is at the edge of the usual 4-to-5 flip range, and F4's 16 was its best draw, so one run can't pin the loss on the cap. But nothing here argues for keeping the cap.

**Decision proposed:** don't submit F5. Next candidate F6: F4 plus the folder exclusion only, no per-file cap, so the map is byte-for-byte F4's on fastapi, requests and httpx and changes only where junk folders exist.

---

## 3F. The map on repositories we never tuned it on: OOD-45, CPU only

**Why.** F4's map was shaped on fastapi, rich and requests. 3E found its source section prints the first 12 hits in the order files sit on disk, and F5's fix named folders seen on rich and fastapi. Question (yours, 2026-11-25): does the map work on any repository?

**What ran.** `map-check/` (self-contained): `map_check.py` runs map variants with bash on all 45 OOD-45 repositories (17 projects; layouts such as `sdk/python/feast`, `py-polars/src/polars`, `package/kedro_viz`, tests in `pint/testsuite/` and `fsspec/tests/`). No model: search terms come from each statement by a fixed rule, identifier-shaped words only (snake_case, camelCase, dotted names, a lone name in inline backticks), in two sets: the first 4 found in the repository (first4) and the 4 in fewest files (rare4). Each on both statements, g1 (rewritten, fix material removed) and g2 (original PR or issue text): 180 runs per variant. Every variant gets the same terms. Scored against the files the gold patch changes. Kaggle `bomera/experiment-05-map-check-ood-45` v1, CPU, 161 s; output in `map-check/results/`.

| Variant | Source section |
| :--- | :--- |
| f4 | F4's map, byte for byte |
| f5 | F5's map, byte for byte (folder exclusion, 3 lines per file) |
| f6-exclude | F5's folder exclusion only |
| rank | No folder names: the 4 non-test files with most hits (the files-by-hits ranking), up to 3 lines from each |
| rank-exclude | rank plus F5's folder exclusion |

**Result** (180 runs each; the gold file is in files-by-hits in 136, the same for all, since that section doesn't change):

| Variant | Gold file on the first source line | Gold file anywhere in the section | Tasks with the gold file in some run (of 45) | Tasks, g1 with first4 terms | Test lines in the section | Junk-folder lines |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| f4 | 32 | 59 | 31 | 7 | 46 | 180 |
| f5 | 33 | 81 | 38 | 8 | 29 | 4 |
| f6-exclude | 33 | 60 | 32 | 7 | 38 | 6 |
| **rank** | **95** | **134** | **42** | **25** | 0 | 39 |
| **rank-exclude** | **95** | **134** | **42** | **25** | 0 | 0 |

Ranking wins in 16 of 17 projects (polars: no variant shows the gold file; tied in py-shiny and cachetools). Biggest gaps: great-tables 7 against 34 of 48, kedro 3 against 10 of 16, feast 3 against 10 of 12. With the model-like case (rewritten report, first terms found), F4 shows the gold file in 7 of 45 tasks and rank in 25.

**Reading.**
- **F4's map doesn't carry over.** On repositories it wasn't shaped on, its source section shows the file to fix in a third of runs. The cause is the order, not the folders: excluding folders alone (f6-exclude) moves 59 to 60. F5's gain (81) came from its per-file cap, which lets more files in, not from the exclusion.
- **Ranking is the general fix.** It uses no folder names and no repository layout: the four files that match the issue's names most, a few lines each. The gold file then leads the section in 95 of 180 runs, and the map's own `## next` line says to read the top source hit.
- **Test conventions also leak.** F4 lets 46 test lines into the source section (pint's `testsuite/`, `test_*.py` outside `tests/`). Ranking drops any `test_` file and shows none.
- **The tests section has the same order flaw.** The gold test file appears in the 10-line tests section in 48 runs, while the nearest test picks it, by hit count, in 75. Not changed in any variant yet.
- **Limits.** Terms come from a fixed rule, not the model; only the map is measured, not whether the agent then solves more. Ranking also gives at most 3 lines per file, the shape suspected in F5's fastapi losses (3E.5), though here the lines come from the files that match most rather than the first on disk.

**Proposed next:** F6 as F4 with the rank source section (rank-exclude only adds the folder names back, for 39 junk lines in 180 runs; rank alone is the layout-free one). A swing run decides whether it holds on the public repositories, where F4's map already worked.

### 3F.1 F6: the ranked source section

**Decided 2026-11-25 (you):** build F6 and run swing. Bundle `bundles/f6-rank/`, hash `6ad56dc925b0`. Against F4, only the source section, replaced byte for byte by the `rank` variant from `map-check/variants.json`:

`grep -rIcE $P --include='*.py' . | grep -v ':0$' | grep -vE '(^|/)tests?/|(^|/)test_' | sort -t: -k2 -nr | head -4 | cut -d: -f1 | while read f; do grep -nE $P $f | head -3 | sed 's|^|'$f':|'; done | cut -c1-140 | head -12;`

Tools, sampling, budgets (28 calls, 8 minutes) and the rest of the prompt are F4's. Prompt 4,540 characters; prompt rules pass.

**Tested before the run**, exact map from the prompt, bash and zsh identical, on the renamed snapshots: fetchkit_7427 (`no_proxy`) leads with `utils.py` including `def should_bypass_proxies`, then `sessions.py`; quickserve_9753 leads with `dependencies/utils.py`; netio_3672 leads with `_parsers.py`; tessel_3676 leads with `traceback.py`; a term with no match prints an empty section and no error. The trade-off seen: tessel_3067 with F5's terms (`URL\|tilde`) shows `examples/` files after `style.py`, as rank names no folders (3F: 39 junk lines in 180 OOD runs).

**Swing run:** `run-f6-rank-swing.ipynb`, swing-20, pinned to `6ad56dc925b0`; inputs dataset updated the same day (F6 bundle confirmed in the listing). Pushed 2026-11-25 as `bomera/experiment-05-arm-f6-rank-swing` v1, queued. Quota before it: about 13 h. Submission notebook `submit-f6-rank.ipynb` prepared, not pushed.

**Result.** Run complete 2026-11-25 (kernel 6,482 s, about 3.6 h of quota; vLLM start-up 358 s); records in `runs/f6-rank-swing/`. **15 of 20, 14 of 19**, against F4's 17 and 16 and F5's 12 and 11. `summarize_run.py`: 557 model calls, 9.79 s per call, 5 call-cap stops (F4 5), 2 time-cap stops (F4 1), mean agent time 300.0 s (F4 253), no agent errors. `trace_review.py`: median first source edit at call 16 (F4 20), 31 full reads (F4 40), 17 failed greps (F4 24).

Against F4, task by task: gained rich_3067 (also F5's one gain); lost three fastapi tasks that F4 solved. What the map showed on each loss, checked against the file F4's winning patch changed:

| Task | File F4 fixed | F4 map | F6 map | F6 outcome |
| :--- | :--- | :--- | :--- | :--- |
| fastapi_11194 | `dependencies/utils.py` | absent | lines 4 to 6 | edited `routing.py`, wrong file |
| fastapi_12942 | `_compat.py` | absent | absent | call cap, no edit |
| fastapi_14459 | `dependencies/models.py` | all 12 lines | lines 7 to 9, after `oauth2.py` and `dependencies/utils.py`; 3 `docs_src/` lines | time cap, empty patch |

**Traces of the two losses where F6's map showed the file** (read 2026-11-25). Neither was lost to the map hiding the file:

- **fastapi_11194.** The map's `dependencies/utils.py` lines were the file's first three matches: two imports (`FormData`, `UploadFile`) and the multipart error message, with nothing pointing at the logic. The only line that looked like logic was `routing.py:241`, `is_body_form = ...`, and the model spent calls 2 to 10 in `routing.py` from there. It reached `get_body_field` in `dependencies/utils.py` at call 11, but its repro test **passed before any edit** (call 18: 2 passed), so it had no failing test to steer by. It then patched a guess into `routing.py` (call 26), and the test still passed. Its first `write_file` also put a backtick in the file name (``tests/test_repro_issue.py` ``), the `mv` to fix it failed on bash quoting, and that stray file went into the patch (2 files changed). F4 wrote its repro at call 2, followed `solve_dependencies` into `dependencies/utils.py` and fixed `_extract_form_body`.
- **fastapi_14459.** The map did its job: the model read `dependencies/models.py` in full at call 3 (F4 read it at call 2). From there both runs looked at the same code. F4 used heredoc checks and edited `models.py` at call 26. F6 spent calls 18 to 26 on a repro test file whose `get_openapi` call it got wrong three times (positional `app`, then `app=`, then `routes=`), ended with 1 failed and 1 passed, and hit the 8-minute cap with no source edit. **Corrected:** this was first read as a map regression; the trace says it was the repro test eating the budget.

So the map loses nothing on these two. What it does show: **the ranked section takes each file's first three matches, which are often imports at the top of the file**, so it names the right file without pointing at the function (11194). And a repro test that passes before the fix, or that takes several calls to get running, costs a task on its own.

**Reading.** OOD-45 says ranking finds the file to fix far more often (95 against 32 runs on the first line). On swing, F6 is 2 tasks below F4, within swing noise (F5 lost rich_3777 with a map identical to F4's). It doesn't pass the paired-run gate: it isn't better than F4 on the set we can measure. **Not submitted**; F4 stays the reference. Quota after the run: about 9.4 h.

### 3F.2 F7: the ranked section without import lines, CPU check

**Decided 2026-11-25 (you):** build F7 and run the CPU check. Why: 32% of F6's source lines on OOD-45 were imports (586 of 1,848; F4 20%), because the first three hits in a file are usually its import block. That is how fastapi_11194 showed `dependencies/utils.py` without pointing at any code in it (3F.1).

**F7**, bundle `bundles/f7-rank-code/`, hash `e0a476d01af2`, prompt 4,581 characters, rules pass. F6 with one filter before each file's three lines:

`grep -nE $P $f | grep -vE 'import |:  *\w+( as \w+)?,$' | head -3`

**The check gained two scores** (`map_check.py`, hash `0faf906d8ef6`): `near_fix`, a shown line in a gold file whose next 40 lines reach a gold hunk (what the map's next step, `grep -n -A 40`, would show), and `import_lines_in_source`. Variants are now read from the F4, F5, F6 and F7 bundles. Run `bomera/experiment-05-map-check-ood-45` v2 (CPU), results in `map-check/results-f7/`. 180 runs, 45 tasks:

| Variant | Gold file in source | Near the fix | Near-fix lines | Import lines | Tasks near the fix |
| :--- | ---: | ---: | ---: | ---: | ---: |
| F4 | 59 | 39 | 189 | 409 | 25 |
| F5 | 81 | 31 | 52 | 520 | 21 |
| F6 | 134 | 39 | 73 | 586 | 23 |
| **F7** | **134** | **42** | **76** | **19** | **24** |

**Reading.** The filter does what it was built for: import lines fall from 586 to 19, and the gold file shows in exactly the same 134 runs. But landing near the fix barely moves, 39 to 42 runs. With imports gone, the first three hits in a file are mostly docstrings, messages and signatures, still not the lines the fix changes. On the fastapi copy with `File|Form`, F7 shows `dependencies/utils.py:463` (`params.File(...)`) where F6 showed two import names, but not `_extract_form_body`, the function F4 fixed. F4 lands near the fix as often (39), by showing up to 12 lines from one file in order. **What ranking adds is the right file (134 against 59), not the right lines.**

F7 passes the gate as set (more near-fix runs than F6, no file lost), by 3 runs of 180. A swing run can't resolve a gap that small; it would only be the safety check before a slot. Notebooks `run-f7-rank-code-swing.ipynb` and `submit-f7-rank-code.ipynb` prepared, not pushed.

### 3F.3 F7 swing run: the time check before a slot

**Decided 2026-11-25 (you):** today's slot goes to F6 or F7; F6's swing projected 10.74 h, above every scored bundle (8.8 to 9.7 h), so F7 got a swing run first, to be submitted only at 10 h or under. Inputs dataset updated (F7's prompt, 4,581 characters, confirmed in the listing). Submit notebook `bomera/experiment-05-submit-f7-rank-code` v1 built `submission.zip`, SHA-256 `e0a476d01af2`, matching the bundle; not submitted.

**Result.** `bomera/experiment-05-arm-f7-rank-code-swing` v1 (kernel 6,113 s, about 3.4 h of quota; vLLM start-up 347 s); records in `runs/f7-rank-code-swing/`. **15 of 20, 14 of 19** (F4 17, F6 15). **Projected 10.15 h, band green**, over the 10 h line set for the slot (F4 9.61, F6 10.74). No task at the 8-minute cap (F6 3, F4 1); 4 call-cap stops; 614 model calls at 8.74 s each; mean agent time 271.5 s by the notebook's timing (F4 255.3, F6 289.3).

Against F4: gained rich_3067 and rich_3782 (no F arm had solved rich_3782); lost fastapi_11194, fastapi_12942, fastapi_14430 and fastapi_9753. Against F6: gained fastapi_14459 and rich_3782, lost fastapi_14430 and fastapi_9753.

**fastapi_9753 ended on the 80-turn limit**, an agent error: 53 `edit_file` calls in a row with the same malformed arguments (`old_string` swallowed into `new_string`), each refused as a missing parameter, taking 457 s. The prompt's fallback (edit through run_command after a missing-argument error) wasn't taken. This is the model's tool-call defect, not the map, but it can happen on the hidden set and it costs time there too.

**Not submitted**: 10.15 h is over the agreed line. Decision returned to you.

**Decided 2026-11-25 (you): submit F7 anyway.** Submitted 10:30 UTC from `bomera/experiment-05-submit-f7-rank-code` v1, `submission.zip` SHA-256 `e0a476d01af2`, ref `58881520`, pending. A timeout would block the next slot while it stays pending.

---

## 4. The `run_command` habits: evidence

From P2's swing run (19 tasks, 464 counted calls), with T1's swing run (P2 with temperature 1.0 and `top_k` 64) added where noted, 38 task runs and 968 calls in all. Counted with `tools/run_command_patterns.py` and `tools/call_mix.py`. Sections 4.1 to 4.5 are in F1; 4.6 is held back.

### 4.1 Grep with context instead of grep then read (in F1)

- **Evidence:** 74 times a grep was followed straight away by `read_file`, 16% of all calls (156 in P2 and T1 together). In 69 of the 74 the read was of the file the grep had just pointed to, and in 28 it started within 40 lines of a grep hit. Separately, 41 of 145 `read_file` calls had no clean range, so the tool returned lines 1 to 150, mostly imports. 38 times the same file was read twice in a row.
- **The change:** print the definition with its body in the search itself: `grep -n -A 40 "def NAME" FILE | head -60`.
- **Caution:** experiment 04's R1 (numbered reads through `run_command`) halved repeat reads without a gain, and its time per call rose 10%. This saves calls rather than changing how reads look.

### 4.2 Chain the edit and its check in one command (in F1)

- **Evidence:** 19 times an edit was followed by a separate check call (33 in P2 and T1). P2's prompt asks for three calls after the first edit: the edit, an import check, then the module's tests. pytest ran in only 9 of 19 tasks. None of P2's 14 heredoc edits stopped on NOT FOUND or was chained with a check.
- **The change:** the edit-and-check command of 3.6 and appendix C.
- **Expected effect:** on paper an edit cycle drops from five calls (edit, import, tests, repair, tests) to two. P2 skipped its own checks in about half the tasks, so the real saving is smaller; the main effect should be that the module's tests run after every edit.

### 4.3 One probe script, not many one-liners (in F1)

- **Evidence:** 27 `python3 -c` probes (39 `python3 -c` calls in all; the other 12 were edits made that way), 15 of the calls back to back. fastapi_9753 spent 11 calls on one-fact standard-library probes; rich_4077 made 13 reproduce calls, several of them new reproduce files.
- **The change:** write one script in `/tmp` that answers every question, printing a labelled line for each, and run it in the same command.

### 4.4 Search the whole repository for several names, not one file for one guessed name (in F1)

- **Evidence:** 76 of 131 greps targeted a single file. 16 greps found nothing, and the harness reports that as an error (grep's exit code 1). Most were guessed names: "Okay, maybe it's not called `get_request_body`" (fastapi_11194). In fastapi_12942 a one-file search failed, then the same name was searched across the package.
- **The change:** idea 1 covers the first search. Later searches: `grep -rnE "A|B|C" --include='*.py' . | head -20`. Ending in `head` also keeps a no-match from showing as an error.

### 4.5 Scratch files out of the patch (in F1)

- **Evidence:** 4 of 19 patches carry root-level scratch files (`reproduce_issue.py`, `verify_fix.py`, `repro.py`), although P2's prompt says to make scratch files in `/tmp`. rich_3782's patch held only `repro.py`: its one "edit" was the scratch file, so its "files_changed above zero" check passed with no source change.
- **The change:** scratch files and probe scripts go in `/tmp`, not in `/workspace`; P2's "remove anything stray" goes.

### 4.6 Copy the nearest existing test as the check (held back)

- **The idea:** after the map has found the tests, copy the closest one into `tests/test_issue_check.py`, change it to the issue's case, and run it before and after the edit. It uses the project's own fixtures, and the harness strips every `test_*.py` and anything under `tests/` from the patch.
- **Why held back:** see 3.5.

---

## Appendix

### A. Sources

- **P2's swing run:** `bomera/experiment-04-arm-p2-eight-minutes-swing` v2, downloaded 2026-11-21 with `kaggle kernels output`. 19 tasks, 14 solved; records in `experiments/experiment-04/runs/p2-eight-minutes-swing/`.
- **T1's swing run:** `experiment-04-arm-t1-temperature-swing` v1. 11 of 19.
- **Run C** (S3 with fix 1): `experiment-04-arm-s3-cap3072-swing` v1. 15 of 19.
- **Disguised-30 snapshots:** `experiments/experiment-03/disguised/snapshots/`, used read-only for 3.3 and 3.6.
- **Swing candidates:** `experiments/experiment-04/reference/swing-candidates.csv` (httpx_3672: ours 7 of 7).
- **Leaderboard:** `kaggle competitions leaderboard gemma-4-developer-agent -d`, 2026-11-21 05:15 UTC, 6,302 teams.
- **Forum:** topic 760126 (the 0.29, the metric patch, tie-breaks, and another team's `agent_tool` results); topic 760471 (queue times of 20 to 24 hours).
- **Harness code:** swegemma 0.2.11, adk_submission 0.2.13, google-adk 1.36.1, from the scorer's wheelhouse.

### B. Tools

| Script | What it does |
| :--- | :--- |
| `build_bundles.py` | Checks every bundle's prompt against the prompt rules and prints the bundle hashes. Copied from experiment 04 |
| `make_run_notebook.py` | Writes an arm's run notebook and Kaggle metadata from `templates/run-notebook.ipynb`. Copied from experiment 04, with this experiment's names and arms |
| `kaggle/push.sh` | Pushes the inputs dataset, check-mode and GPU runs, and submit notebooks. Copied from experiment 04 |
| `make_submit_notebook.py` | Writes an arm's self-contained submit notebook (files in cells, rule checks, deterministic zip, hash check) and its Kaggle metadata. Copied from experiment 04; files with backslashes are written as raw strings |
| `kaggle/submit-f4-tool-output/submit_when_free.sh` | Waits until run C is no longer pending, then submits F4 from its submit notebook's output |
| `tools/compile_check.py` | Compiles a bundle with the scorer's compiler and prints the agent tree. Copied from experiment 04 |
| `tools/summarize_run.py` | Turns a downloaded run into `runs/NAME/outcomes.csv` and `meta.json`. Copied from experiment 04 |
| `tools/f1_checks.py` | Reads 3.7's mechanism checks, call-cap stops and solves from a downloaded run, optionally limited to a task list |
| `tools/first_command_check.sh` | Runs idea 1's command on an unpacked snapshot, to read its output and check its size |
| `tools/template_check.sh` | Runs F1's edit-and-check, definition-read and probe templates on a throwaway snapshot copy, case by case (3.6) |
| `tools/call_mix.py` | Classifies every counted call in a run's traces per task: search, read, reproduce, edit, test, git; first edit; whether tests were looked at |
| `tools/run_command_patterns.py` | Counts the wasteful patterns in section 4: errors, no-match greps, probes, reads without a range, failed edits, and adjacent pairs one command could do |

### C. F1's prompt

`bundles/f1-map-first/submission/prompts/system.md`, 3,635 characters, bundle `bcbe5a701241`.

````text
You fix one issue in the Python repository at /workspace. Tests written by the project's
maintainers, which you cannot see, will check your fix. You have 28 tool calls and 8 minutes.
get_status and submit_patch are free; check get_status around call 10 and call 20.

First call, map the code. Pick three to five exact names from the issue, each a single word
without spaces: identifiers, environment variables, parameters, distinctive message words.
Make one run_command with the command P='NAME1|NAME2|NAME3'; echo '## files by hits'; grep -rIcE $P --include='*.py' . | grep -v ':0$' | sort -t: -k2 -nr | head -10; echo '## source'; grep -rInE $P --include='*.py' . | grep -vE '(^|/)tests?/' | cut -c1-140 | head -12; echo '## tests'; grep -rInE $P --include='test_*.py' . | cut -c1-140 | head -10
The tests section shows how the project already calls this code; the hidden tests will look
like these. If a section is empty or full of unrelated hits, run it once more with the class
or module names the issue implies.

Plan:
- Calls 2-6, read. To see a function or class, use run_command with the command
  grep -n -A 40 'def NAME' FILE | head -60, which prints it with its body. For other code,
  use read_file with both start_line and end_line, at most 80 lines. Later searches: one
  grep over the whole repository for several names at once, ending in | head -20.
- By call 10 you must have edited source code. If unsure, make your best minimal fix now
  and refine it afterwards.
- To check how something behaves, write one script in /tmp that answers every question at
  once, printing a labelled line for each, and run it in the same command.
- After call 20, no new exploration. Finish.
- Whenever you are unsure what has already been done, look at the working-tree status
  and diff first. The diff is the true record of your edits.

Edit and check in one call: run_command with the command cd /workspace && python3 - <<'EOF' && python3 -c 'import PACKAGE' && python3 -m pytest -x -q TEST_FILE 2>&1 | tail -15
p = 'PATH'; s = open(p).read()
old = '''OLD TEXT'''
new = '''NEW TEXT'''
if new in s and s.count(old) == s.count(new) * new.count(old):
    print('ALREADY APPLIED')
elif s.count(old) == 1:
    open(p, 'w').write(s.replace(old, new)); print('EDIT APPLIED')
else:
    print('NOT FOUND'); raise SystemExit(1)
EOF
TEST_FILE is the module's existing test file. There is no tool named python3, grep or cd.
- EDIT APPLIED or ALREADY APPLIED means the file is changed, whatever error follows it.
- NOT FOUND changes nothing and stops the command. Re-read those exact lines, then retry.
- For a one-line change, edit_file is fine; then run the import check and tests as above.
- If a tool reports a missing argument, switch to this command for that edit.
- Make at most one repair after the tests, then run the same command again.

The fix:
- Use exactly the names, messages, parameters and behaviour the issue states.
- Fix every place with the same logic: sync and async variants, aliases, other
  constructors, re-exports. Keep public signatures; give new parameters defaults.
- Change library source only. Changes to tests and test configuration are discarded.
- read_file, edit_file and write_file work only inside /workspace. Scratch files and
  probe scripts go in /tmp, not in /workspace. The environment is offline; packages are
  installed.

Finish: look at the working-tree status and diff, then call submit_patch and confirm
files_changed is above zero. Once submit_patch has succeeded, your next reply is one short
sentence of plain text, which ends the task.

Think briefly, a few sentences per step, then act.
````
