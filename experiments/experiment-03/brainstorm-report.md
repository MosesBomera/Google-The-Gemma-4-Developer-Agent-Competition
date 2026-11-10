# Experiment 03: Brainstorm Report

Written on 2026-11-07, after experiment 02 closed with arm D3 as its outcome. The report does three things:

- records where experiment 02 ended;
- reviews the 17 tasks D3 failed, from its traces;
- proposes what experiment 03 should test, including the ideas from the original nine that were never tried, and new ones.

Nothing here has run on a GPU yet. The four small checks in [section 3](#3-checks-run-for-this-report) ran on CPU, against the competition's own repository snapshots.

> **Update, 2026-11-10.** The leaderboard has since scored D at 0.08, D3 at 0.13 and B at 0.15. D3's toolkit showed no gain over B there, so the proposal in section 8 (toolkit v2 on D3) is on hold. See [novel-ideas-report.md](novel-ideas-report.md) for the diagnosis and the revised plan. The trace analysis in sections 2 and 3 still stands.

---

## In plain terms

- **Where we are.** D3 solved 13 of 30, the best run so far. D3 is the checking toolkit, on arm B's pace settings, with 36 tool calls. D was submitted on 2026-11-07, and its score is still pending. D3's submission notebook is ready.
- **What D3's failures show.** 7 of the 17 failed tasks can't be solved from the issue text: the hidden tests expect names or wording the issue doesn't give, or a large feature the issue barely describes. The other 10 fail in three ways that tools can attack:
  - **Incomplete fixes (4).** The edit is right but misses a second place, such as the caller of the changed function or the repository's own warning class.
  - **Regressions nobody tested (3).** The patch broke existing tests, and `check.py` never ran them, because it picks tests by file name. fastapi_14448 broke the same test file in all five of our runs.
  - **Exploration and wasted calls (3).** Searching that never stops, and edits that fail. One task sent 8 broken `edit_file` calls, the known parser bug, each one a wasted model turn.
- **Only 6 dev tasks decide every comparison.** Across our five 30-task runs, 8 tasks were always solved and 16 never. Every difference between arms came from the same 6 tasks. Experiment 03 has to convert some of the 16, and measure in a way that doesn't rest on so few tasks.
- **The main proposal: tools that do the work.** The model uses a script when it is given an exact command, and it ignores prompt rules. So move the remaining work into scripts:
  1. **`edit.py`.** One call applies several edits at once, refuses an edit that would break compilation, and checks the result itself. `edit_file` and `write_file` are dropped (idea 9).
  2. **A background baseline.** The model's thinking takes 92% of each task's time, and the sandbox's CPUs sit idle meanwhile. They run the existing tests once and record which tests run which functions. `check.py` then runs exactly the tests that exercise the edited code.
  3. **`locate.py`.** It finds where the issue's names are defined, splits names that don't exist yet into parts, and shows the commit that introduced the feature the issue builds on. That last part is idea 3, git history, in a new form.
  4. **A better `check.py`.** It also lists the callers of every changed function and reruns a pinned reproduction script.
- **Four quick checks support this.**
  - On rich_3180, the coverage map picked 29 tests, and 12 of them fail on D3's actual patch. D3's `check.py` had reported CHECK PASS.
  - On rich_3777, the name-splitting search finds the exact lines the reference fix changes.
  - On rich_3777 again, the git-history lookup finds the exact files the reference fix changes.
  - On rich_3052, the caller list names the one function D3 missed.
- **Arm C runs too** (the pinned issue and the state line), as decided on 2026-11-07.
- **Skills and sub-agents:** keep the skill only as the installer, and add no sub-agents ([section 6](#6-skills-and-sub-agents)).

---

## 1. Where experiment 02 ended

| Arm | Bundle | Solved of 30 | Projected hours | Outcome |
| :--- | :--- | ---: | ---: | :--- |
| Experiment 01 (control) | `1b0385d9c574` | 9 | 10.01 | Leaderboard 0.13, then 0.15 on a second draw |
| B, pacing | `8cd4cd278390` | 10 | 8.86 | Rejected; its settings became every later arm's base |
| D, toolkit | `cc52663a69d9` | 12 | 9.96 | Rejected on mechanism checks. Submitted 2026-11-07 (ref `58086478`), score pending |
| D2, command-format fix | `b99fa8abdac9` | 10 | 8.56 | Rejected against D |
| **D3, 36 calls** | `8ab357e5b9ee` | **13** | **9.69** | **Adopted as the base.** Submission notebook built and hash-checked, not pushed |

Still open from experiment 02:

- D's leaderboard score.
- D3's submission, at the next free slot.
- Failure labels for D3's 17 failures. This report does them, in [section 2.2](#22-the-17-failures-labelled).

The public leaderboard on 2026-11-07: one team at 0.29, then a large group at 0.24. Our best is 0.15.

---

## 2. What D3's traces show

The source is D3's run output, `bomera/experiment-02-arm-d3-toolkit` version 1, downloaded again for this report; its zip matches the earlier copy byte for byte. The cross-run counts also use the saved outputs of experiment 01, B, D and D2.

### 2.1 Where the time and the calls go

| Measure | D3, 30 tasks |
| :--- | :--- |
| Share of agent time spent waiting on the model | **92%** (7,082 of 7,719 s) |
| Tokens the model generated | 234,570: about 7,800 per task, or roughly 4 minutes of decoding at 33 tokens/s |
| `check.py` run time | 32 runs: median 3.1 s, 90th percentile 6.2 s, longest 91 s |
| `finish.py` and `outline.py` run time | Median 1.0 s and 0.1 s |
| Calls spent editing | 122: `edit_file` 66, `write_file` 30, hand-written Python edit scripts 26 |
| Editing calls that failed | 24 (20%) |
| `edit_file` calls that lost `old_string` | 9. fastapi_15800 sent 8 of them, 6 back to back. They don't use up the call budget, but each costs a model turn, about 10 s |
| Shell-quoting and snippet syntax errors | 14, most of them in `python3 -c '…'` commands |
| Reads of a line range already read in the same task | 51 |

What follows from this:

- **The sandbox is idle 92% of the time.** Its 2 CPUs wait while the model thinks. Work moved there costs neither calls nor model time.
- **Generated tokens are the clock.** A saved call saves about 10 s. A tool that answers a question directly also saves thinking. In rich_3180 the model traced `chop_cells` by hand in its thinking, 4,500 characters at a time, and ran out of time.
- **Checks are cheap.** A typical `check.py` run takes 3 s, so a check after every edit doesn't hurt the timing.
- **Editing is the largest avoidable cost.** About one call in seven is an edit, and one edit in five fails.

### 2.2 The 17 failures, labelled

| Task | What happened | Label | What would have helped |
| :--- | :--- | :--- | :--- |
| rich_3052 | The same patch as the reference, except `process_response`. That function is the only caller of the changed `check_choice`, and it must return the canonical choice. The hidden test fails on `'FoO' == 'foo'` | incomplete fix | The callers of the changed function in `check.py`'s output (3.4) |
| fastapi_14964 | `@deprecated(message)` without `category=FastAPIDeprecationWarning`, the repository's own class, which already exists in `fastapi/exceptions.py`. The hidden tests call `pytest.warns(FastAPIDeprecationWarning, …)`. About 6 calls went on repairing `\n` sequences that `edit_file` wrote literally | convention miss | A search showing how the repository already deprecates things, and the tests that check it; `edit.py` |
| rich_3535 | Found the right regex and made one of the three changes the reference makes, then stopped with 11 calls left | incomplete fix | Little. The missing range is a design choice the issue doesn't state |
| fastapi_13786 | A change across many security classes: 10 `edit_file` calls, 2 of them refused because the text occurs 3 times. A header value differs from what the tests expect | incomplete fix | A multi-block `edit.py` saves the calls; the header value is a detail the issue doesn't settle |
| fastapi_14448 | Broke existing tests in `tests/test_dependency_wrapped.py`, as in every run. `check.py` found "no related tests". Hit the 7-minute cap after one restart | regression | Tests chosen by coverage (N1) |
| fastapi_14099 | Broke 8 existing tests in `tests/test_dependency_contextmanager.py`. `check.py` ran three routing test files (18 passed). Finished at 418 s | regression | Tests chosen by coverage; still a hard fix |
| rich_3180 | Reversed `chop_cells`' output and broke 6 existing wrap tests in `tests/test_text.py`. `check.py` ran `tests/test_cells.py` (4 passed). 415 s, much of it hand-tracing code in the thinking | regression | Tests chosen by coverage (3.1); a pinned reproduction. Still hard: the reference rewrote the wrapping logic |
| rich_3777 | The first grep showed the `TTY_COMPATIBLE` handling in `Console`. Then about 25 calls went on `progress.py`, `live.py` and `status.py`. The only edit, at call 36, left an unmatched `)` | exploration, broken patch | `locate.py`'s name splitting (3.2) and precedent commit (3.3); `edit.py` refuses the broken edit |
| rich_3472 | "fix for missing field in dataclass": visited every dataclass in the package and never edited. The fix is one line in `rich/pretty.py` | wrong location | A reproduction. A dataclass with an unset field, passed to `pprint`, raises inside `pretty.py` |
| fastapi_14482 | A hard fix behind a short issue; ran out of time and calls. The last 6 calls went on rewriting and rerunning `repro.py`, after a `write_file` to `/tmp` was refused | budget | A pinned reproduction that `check.py` reruns; `edit.py` |
| fastapi_14479 | Used the issue's exact error message. The hidden test expects different wording | spec mismatch | Nothing |
| fastapi_13713 | Named the parameter `external_docs`, as the issue does; the tests use `openapi_external_docs`. It also put `externalDocs` under `info`, though the issue says "root" | spec mismatch | A reproduction would fix the placement, not the name |
| fastapi_15030 | A one-line issue ("Add support for Server Sent Events"). The tests import `fastapi.sse.ServerSentEvent` | underspecified | Nothing |
| fastapi_15661 | An issue that is only a pull-request template. The reference adds a 216-line script | underspecified | Nothing |
| fastapi_15800 | A new `app.frontend()` feature with 47 hidden tests. Sent 8 `edit_file` calls without `old_string`, each a wasted turn | underspecified | `edit.py` removes the failure; still unlikely |
| fastapi_14962 | A large feature behind a one-line issue. `check.py` reported a new failure at call 28, and the remaining 8 calls went on investigating it, with no repair | underspecified | Unlikely |
| fastapi_14609 | A 20-file refactor. It re-read the same files across 3 compactions (11 re-reads). A hand-written rewrite at call 32 broke the file, and `finish.py` caught it on the last call | budget, broken patch | Too big for the budget. `edit.py` would have refused the broken rewrite |

| Label | Tasks | Count |
| :--- | :--- | ---: |
| Can't be solved from the issue text (spec mismatch or underspecified) | 14479, 13713, 15030, 15661, 15800, 14962, 14609 | 7 |
| Incomplete fix or convention miss | rich_3052, 14964, rich_3535, 13786 | 4 |
| A regression the checks never tested | 14448, 14099, rich_3180 | 3 |
| Exploration, wrong location or budget | rich_3777, rich_3472, 14482 | 3 |

The hidden tasks were kept only if a strong model solved them or missed by one assertion (743817, staff). So the hidden set should hold fewer of the first kind, and relatively more near misses like rich_3052 and fastapi_14964. Tools that make a fix complete should be worth more there than on our dev set.

### 2.3 Regressions `check.py` never ran the tests for

**Method.** For each unresolved task, each failing hidden-test node was classed in one of two ways: a test the hidden test patch adds or changes, or an untouched existing test. An existing test that fails means the agent's patch broke it.

| Run | Task | Existing tests broken | Test file | Did any `check.py` or pytest run cover that file? |
| :--- | :--- | ---: | :--- | :--- |
| Experiment 01 | fastapi_14448 | 4 | `tests/test_dependency_wrapped.py` | No |
| B | fastapi_14448 | 7 | `tests/test_dependency_wrapped.py` | No |
| B | fastapi_13786 | 2 | `tests/test_security_api_key_*.py` | No |
| D | fastapi_14448 | 8 | `tests/test_dependency_wrapped.py` | No |
| D2 | fastapi_14448 | 4 | `tests/test_dependency_wrapped.py` | No |
| D2 | rich_3777 | 1 | `tests/test_console.py` | Yes |
| D3 | fastapi_14448 | 4 | `tests/test_dependency_wrapped.py` | No |
| D3 | fastapi_14099 | 8 | `tests/test_dependency_contextmanager.py` | No |
| D3 | rich_3180 | 6 | `tests/test_text.py` | No |

**8 of 9 were never tested.** `check.py` scores test files by name: `test_<module>.py`, or a test file that mentions a changed function. That misses the test files that matter most:

- **fastapi_14448** changes `fastapi/dependencies/models.py`. There is no `tests/test_models.py`, and the feature's own test file never names `models` or `_unwrapped_call`. So `check.py` reported "no existing test file mentions the changed code" and passed.
- **rich_3180** changes `chop_cells` in `rich/cells.py`. The wrap tests in `tests/test_text.py` call it through `Text.wrap`, then `divide_line`, then `chop_cells`, and never name it.

Collection errors (exit code 2) are left out of this table. In fastapi_15030, 15661 and 14609, the test modules import names the fix should have added. In fastapi_13786 (experiment 01, D, D2) and fastapi_9753 (D2), a broken patch stopped the package importing.

### 2.4 Only 6 dev tasks decide every comparison

| Solved in | Tasks |
| :--- | :--- |
| All 5 runs (8 tasks) | fastapi_14297, fastapi_9555, httpx_3672, requests_7205, rich_2725, rich_2943, rich_3067, rich_3882 |
| 1 to 4 runs (6 tasks) | fastapi_9753 (4), requests_7427 (4), fastapi_9425 (2), rich_3676 (2), rich_3777 (1), rich_3782 (1) |
| No run (16 tasks) | fastapi_13713, 13786, 14099, 14448, 14479, 14482, 14609, 14962, 14964, 15030, 15661, 15800, rich_3052, rich_3180, rich_3472, rich_3535 |

The five runs are experiment 01, B, D, D2 and D3. Every score from 9 to 13 is the 8 fixed tasks plus 1 to 5 of the 6 swing tasks. What follows:

- **A real gain has to come from the 16.** 7 of them can't be solved from their issue text ([section 2.2](#22-the-17-failures-labelled)), which leaves about 9 real targets.
- **The ±2 noise is the swing tasks flipping.** Three net wins on one 30-task run stays the bar for "real", or a second run.
- **Mechanism checks and CPU replays should carry more weight** than the solved count ([section 8.3](#83-phase-0-cpu-checks-and-replays)).

A community audit reached the same conclusion for the public set: 61 of the 129 public tasks can't tell agents apart in its sandbox (756400).

---

## 3. Checks run for this report

All four ran on CPU, on macOS with Python 3.12. They used the competition's repository snapshots (`snapshots/<task>.tgz`, downloaded with the Kaggle CLI) and wheels from `data/wheels.zip`.

### 3.1 Tests chosen by coverage catch rich_3180's regression

1. A 60-line pytest plugin used Python's `sys.monitoring` to record which functions in `rich/` start during each test.
   - Each function's event is switched off after its first hit and switched back on when the next test starts, so the overhead stays small.
   - It also saves each test's outcome and duration.
2. The rich suite has 745 tests here; two modules were skipped for packages not installed locally. It took **4.2 s without the plugin and 4.4 s with it**.
3. According to the map, **29 tests run `chop_cells`**: 8 in `tests/test_text.py`, 12 in `test_traceback.py`, 5 in `test_inspect.py`, 3 in `test_logging.py` and 1 in `test_layout.py`. None of them names `chop_cells`.
4. With D3's actual patch applied, those 29 tests took **0.5 s, and 12 failed**. They include the six wrap tests the grader also failed, plus five in `test_inspect.py` and one in `test_layout.py`. All 12 pass on the original code.

So a coverage-based check at D3's call 14 would have said `CHECK FAIL: 12 test(s) fail that passed before your edit`. D3's `check.py` ran `tests/test_cells.py` (4 passed) and said `CHECK PASS`.

**Still unknown:** how long fastapi's much larger suite takes in a 2-CPU sandbox (G2 in [section 8.3](#83-phase-0-cpu-checks-and-replays)).

### 3.2 Splitting a missing name finds rich_3777's edit site

`TTY_INTERACTIVE` has no hits, because the fix is what adds it. Splitting it and searching definitions and assignments of `interactive` first gives:

```text
rich/console.py:631   force_interactive: Optional[bool] = None,
rich/console.py:734   self.is_interactive = (
rich/live.py:273      if self.console.is_interactive:
```

The reference patch inserts its code just above line 734. D3 found that line at call 32. D, which solved the task, searched for `is_interactive` directly.

### 3.3 Git history finds rich_3777's precedent

The issue says the new variable "adds to the new `TTY_COMPATIBLE`". On the snapshot's 4,245 commits, `git log -S TTY_COMPATIBLE` took 0.8 s and returned:

```text
74a97f43  New environment var   rich/console.py, tests/test_console.py
ad4a215b  added to diagnose     rich/diagnose.py
```

The reference fix changes exactly `rich/console.py` and `rich/diagnose.py`. This is idea 3 in a new form. `twins.py` ranked files by how often they change together, and failed. This asks a different question: which commit introduced the thing the issue builds on?

### 3.4 The caller list names rich_3052's missing function

`check_choice` has one caller, `process_response` at `rich/prompt.py:235`. The reference changes that function to return the canonical choice. D3 didn't touch it, and the hidden test fails on `'FoO' == 'foo'`.

### 3.5 Facts about the harness that the designs rely on

These come from the cached sources of `google-adk` 1.36.1, `adk_eval_core` and `swegemma` 0.2.11, and from the public `Dockerfile.sandbox`.

- **Scripts can't see the issue.** `run_skill_script` writes a wrapper and runs `python3 /workspace/.adk_exec_<id>.py`. No session state reaches it. The model has to pass the issue's terms as arguments.
- **A background job has to detach itself.**
  - The subprocess sandbox kills a command's whole process group when the command returns.
  - The Docker sandbox runs `timeout -k 5s N sh -c '<command>'` and reads the output until the stream closes.
  - So a background job needs its own session (`setsid`), and must not hold the command's output pipes.
  - In principle it then survives in both sandboxes. Docker still needs a test (G1).
- **The scorer runs Python 3.13** (`FROM python:3.13-slim`); our Kaggle runs use 3.12.13. `sys.monitoring` exists in both.
- **Compaction keeps only text.** The summariser sees the model's text and thinking, and none of the tool results. A state line printed by a script is lost at compaction unless the model repeats it in its thinking.

---

## 4. The unexplored ideas from the nine

| # | Idea | In experiment 02 | Verdict for experiment 03 |
| :--- | :--- | :--- | :--- |
| 1 (part) | `twins.py` | Dropped: found 3 of 62 reference files in the replay | **Replace it, don't revive it.** Split it into the two questions the traces support: who calls the function I changed (3.4), and which commit introduced what the issue builds on (3.3) |
| 2 | Pin the issue with `{problem_description}` | Not built (arm C) | **Run it, as arm C.** It also helps incomplete fixes, because the exact names and messages stay in view after a compaction |
| 3 | Git history as a guide | Not tried | **Try it, as precedent commits inside `locate.py`** (3.3). 29 of the 30 dev snapshots have 3,800 to 7,400 commits. Whether the hidden repositories keep their history is unknown, so the tool has to be useful without it |
| 5 | A state line in the thinking | Not tried (arm C) | **Run it, as arm C** |
| 7 | Try two fixes, keep the better | Not tried | **Not inside a task:** 36 calls and 7 minutes don't fit two attempts. **Do it with the two final submissions instead.** The private score is the better of the two (752220), so choose finals that fail on different tasks. A cheap in-task version: `check.py` remembers the last state that passed, and `finish.py` warns when the final state is worse |
| 8 | A training-free adapter for shorter thinking | Not tried | **Defer.** Timing is green at 9.69 h. Every published LoRA tied or lost, and adapters slow each call by 11 to 29% |
| 9 | Declare fewer tools | Not tried | **Try it, inside arm E.** Drop `edit_file` and `write_file` once `edit.py` exists. That removes the lost-`old_string` failure entirely (9 calls in D3). Keep `read_file` this round |

Ideas 4 (read code by function, through `outline.py`) and 6 (the installer stage) shipped in D, D2 and D3, and they stay.

---

## 5. New ideas

Each idea names the failure it targets, the evidence for it, and the cheapest way to test it.

### N1. A background baseline with per-test coverage

- **Targets:** regressions `check.py` never tests (8 of 9 in [section 2.3](#23-regressions-checkpy-never-ran-the-tests-for)). It also removes the rerun on the original code that `check.py` does today, which can take up to 60 s.
- **How it works:**
  1. `install.py` copies the package and its tests to a scratch directory.
  2. It starts a detached, low-priority pytest run there, with the plugin from 3.1.
  3. The run writes three things under `.git/g4t/`: each test's outcome, each test's duration, and a map from each function to the tests that run it.
  4. `check.py` maps the changed lines in the diff to functions, and runs the tests that execute them. It takes the most specific and fastest tests first, within a time budget.
  5. To tell a new failure from an old one, it reads the baseline instead of rerunning the original code.
- **Fallback:** until the map is ready, `check.py` picks tests by name, as it does today.
- **Evidence:** [section 3.1](#31-tests-chosen-by-coverage-catch-rich_3180s-regression). It uses CPU that sits idle 92% of the time, and no model calls.
- **Risks:**
  - the time fastapi's large suite takes;
  - memory, with 4 GiB per sandbox;
  - tests that clash over network ports;
  - flaky tests reported as new failures. Rerunning a failing test once before reporting it handles this;
  - whether the job detaches properly under Docker (G1).
- **A second use:** `outline.py NAME` can append the tests that run that function. That points the model at the test file where the hidden test will most likely be added, and at its conventions.

### N2. `edit.py`: one call, several edits, checked before anything is written

- **Targets:**
  - the 24 failed edits;
  - the 9 lost-`old_string` calls;
  - the 14 quoting errors;
  - broken final patches (fastapi_14609 and rich_3777 both ended broken);
  - changes that took 7 to 10 edit calls (rich_3052, fastapi_13786).
- **How it works:** the model sends a heredoc of one or more blocks. Each block names a file and gives the text to find and its replacement, in the search/replace format models know from Aider. The script then:
  - matches the text exactly, then with flexible whitespace and indentation;
  - applies all the blocks or none of them;
  - refuses a result that doesn't compile or adds an undefined name, says why, and leaves the files as they were;
  - prints the closest match, with line numbers, when a block isn't found, which saves a re-read;
  - prints `EDIT APPLIED`, a short diff and a quick check: compile, import, and the tests the coverage map selects, about 3 s in all;
  - reports `ALREADY APPLIED` for an edit that is already in place, and ignores a stray backtick after the last block.
- **The only edit route.** With `edit_file` and `write_file` gone (idea 9), all source edits go through `edit.py`. Scratch files go to `/tmp` through `run_command`.
- **A check after every edit, by construction.** The prompt asked for one after the first edit and got it in 15 of 29 tasks.
- **Test:** replay every failed edit from D, D2 and D3 (G4), and put heredoc commands through the parser go/no-go (G5).

### N3. `locate.py`: a ranked first search

- **Targets:** exploration that never stops (rich_3777 explored for 34 calls), the wrong location (rich_3472) and convention misses (fastapi_14964).
- **How it works:** the model passes 3 to 8 terms from the issue as arguments. The script:
  - lists, for each term, its definitions and assignments before its uses, each with the enclosing function, across the package (not tests or docs);
  - splits a term that has no hits into parts (`TTY_INTERACTIVE` becomes `interactive`);
  - ranks files by how many of the rarer terms they contain, and shows the top 5;
  - adds the precedent commit for up to two terms (3.3), with a time limit;
  - lists the test files most related to the terms, which show the repository's conventions.
- **Evidence:** sections 3.2 and 3.3. It also replaces the "batched first search" rule, which the model followed in 1 of 30 tasks in arm B.
- **Test:** a CPU benchmark on the 129 public tasks (G6). Does the reference patch's file appear in the top 3? Try two sets of terms: terms taken from the issue automatically, and the terms D3's coder actually searched for. Compare both against plain grep counts.

### N4. An impact report in `check.py`

- **Targets:** incomplete fixes like rich_3052.
- **How it works:** after the tests, it lists the callers of each changed function, inside the package and with their enclosing functions. It also lists other definitions with the same name, such as sibling classes and sync and async twins.
- **Evidence:** [section 3.4](#34-the-caller-list-names-rich_3052s-missing-function). It is cheap: a grep plus the syntax tree.

### N5. `repro.py`: a pinned reproduction

- **Targets:** rich_3472 (where is the bug?), fastapi_13713 (does the fix do what the issue says?) and fastapi_14482 (6 calls spent rewriting `repro.py`).
- **How it works:**
  1. The model passes a short Python snippet in a heredoc.
  2. The script saves it under `.git/g4t/repro/` and runs it.
  3. On an exception, it prints only the package's frames, with their source lines, and names the crash site.
  4. `check.py` and `finish.py` rerun every pinned snippet and say whether it still fails.
  A snippet with asserts becomes the model's own fail-to-pass test.
- **Evidence:** D3 already wrote or ran a reproduction in 17 of 30 tasks, including 12 of the 13 it solved. It wrote them as loose files that cost a `write_file` call and a clean-up.

### N6. The clock in every toolkit output

- **Targets:** the 7 call-cap stops, and milestones the model doesn't track (`get_status` was called in 2 of 30 tasks).
- **How it works:** `install.py` records the start time. Every script ends with one line, such as `[g4t] minute 4.6 of 7, no source edit yet: make your best edit now`. The script knows from `git diff` whether a source edit exists, so the hint fits the task's state.
- With `locate.py` and `edit.py` in every task, the line appears several times per task, not only in the 22 tasks that used `outline.py`.

### N7. Let the installer stage do free work

The installer's call is already paid for. Besides copying the scripts, `install.py` can start the background baseline (N1) and record the start time (N6). It has nothing from the issue ([section 3.5](#35-facts-about-the-harness-that-the-designs-rely-on)), so finding the code stays with the coder.

### N8. Measure with replays, not only with runs

- Replay saved patches and traces offline on Kaggle CPU, as `toolkit-replay.ipynb` did in experiment 02:
  - coverage-based selection on the 150 saved patches (5 runs × 30);
  - `edit.py` on every failed edit;
  - `locate.py` on the 129 public tasks.
- These answer "does the mechanism work?" with far more power than a 30-task GPU run, and use no GPU quota.
- Running existing tests needs each task's packages installed, so this replay has to use the scorer-like task setup from the run notebooks, on CPU. Experiment 02's replay ran only the static checks.

### N9. A second task set, richer in swing tasks

- Keep `dev-set-30.txt` for the paired runs against D3. Its existing run is a free control.
- Build a set of about 20 untried public tasks that pass with the reference patch and fail without it in our sandbox, preferring small fixes. Run D3 and the best new arm on it once each.
- OOD-44 stays the final check if quota allows. It has 17 other repositories and small fixes, so it is the closest in style to private repositories. It costs about 4.5 h of L4×4 per bundle (experiment 01, task 2.2).

### N10. More run capacity on TPU

A community report says Gemma 31B on Kaggle's TPU v5e-8, with vllm-tpu, matched the GPU results (750907). A TPU run notebook would roughly double the runs a week allows. It needs its own go/no-go: the same tool-call parser version and comparable timing.

---

## 6. Skills and sub-agents

**Keep skills for delivery only.**

- The one skill we use installs the toolkit with a single installer call. It worked every time: 70 of 70 installer runs in D (30 starts and 40 restarts), and 30 of 30 tasks in D3.
- The coder never calls `run_skill_script` itself. Its `args` is an array, and a malformed array can hang the server for the rest of the run (753973). Everything the coder runs goes through `run_command`, as a single string.
- Skill text that the model can load on demand (`load_skill_resource`) goes unused unless forced, and each load costs a call (750350, 747923).

**Don't add sub-agents.**

- Every sub-agent shares the task's single call budget and clock (`swegemma/context.py`). A locate or review stage takes calls from the coder.
- Public results agree. A single agent solved 27 of 70, against 16 for a two-agent design (Gluzdov). A 12B coder with a reviewer scored 3 of 31, against 4 of 31 alone (750974), and an analyser added 1 of 129, within noise (746250).
- `ParallelAgent` with tools is broken in ADK 1.36, and `LoopAgent` can't stop early, because `exit_loop` isn't an allowed tool.
- **Considered and set aside:** a reviewer with no tools, wrapped as an `agent_tool`, with `{problem_description}` in its instruction. The coder would call it once before finishing, for a fresh-eyes check that the fix is complete. It would cost a call and 10 to 30 s, and it could report gaps that aren't there. `check.py`'s caller list (N4) and the pinned issue (arm C) target the same failures without a second model.

The stronger use of the pipeline is the one we already have: an installer stage that costs one call and sets up everything else (N7).

---

## 7. Ideas set aside

| Idea | Why not now |
| :--- | :--- |
| More tool calls (40 or more) | 36 calls didn't reduce call-cap stops: 7 in D2 and 7 in D3. Tasks that explore keep exploring |
| More prompt rules | Ignored in practice: edit by call 10 (arm B), no new exploration after call 25 (rich_3777), `get_status` at calls 10 and 25 (2 of 30 tasks) |
| Graph tools | No gain in any published test. The new audit measured 47% with them and 50% without (756400) |
| LoRA for the main track | No published adapter beats its base, and adapters slow every call |
| A separate locate agent | It shares the coder's budget, and two-agent designs scored worse in public runs |
| Temperature 1.0 with `top_k` 64 | Mixed evidence, and a config-only change sits inside our noise. A cheap later arm if a run slot is free |

---

## 8. Proposed experiment 03

### 8.1 Arms

All arms keep D3's settings: `max_tool_calls` 36, 7 minutes per task, `thinking_budget` 2,048.

| Arm | What changes | Targets |
| :--- | :--- | :--- |
| D3 (control) | Nothing. Its 13-of-30 run is the control. A second draw only if quota allows | |
| **E: toolkit v2** | `edit.py` (N2), with `edit_file` and `write_file` dropped (idea 9); the background baseline and coverage-based `check.py` (N1); the caller list (N4); `locate.py` with precedent commits (N3, idea 3); `repro.py` (N5); the clock line (N6). The coder's prompt is rewritten around six exact commands | Regressions, wasted edits, exploration, incomplete fixes |
| **C: memory** | D3 plus the pinned issue and the state line (ideas 2 and 5), as decided on 2026-11-07 | Repeat calls after a compaction (32 in D3); exact names and messages |
| EC | E and C together, if both promote | |

E bundles several changes into one arm on purpose. With only 6 swing tasks, single-change arms can't be told apart on 30 tasks. Instead:

- Each part gets its own mechanism check ([section 8.5](#85-gates-and-mechanism-checks)) and its own CPU replay ([section 8.3](#83-phase-0-cpu-checks-and-replays)).
- A part that fails its replay is left out before the GPU run.
- If E promotes, an ablation can come later.

### 8.2 Toolkit v2, command by command

Each command runs through `run_command`.

| Command | Replaces | When the model uses it |
| :--- | :--- | :--- |
| `locate.py` with terms | The batched-grep rule | The first call |
| `outline.py`, a path and optionally a name | Itself, plus the clock line and the tests that run the named function | Before reading a long file |
| `repro.py` with a heredoc snippet | Hand-written `repro.py` files | Issues with an example or a traceback |
| `edit.py` with a heredoc of edit blocks | `edit_file`, `write_file` and hand-written Python edits | Every source edit |
| `check.py` | Itself, now with coverage-based selection, baseline outcomes, the caller list and the pinned reproductions | After a group of edits, and before finishing |
| `finish.py` | Itself, now also rerunning the pinned reproductions, and warning if the state is worse than the last one that passed | Just before `submit_patch` |

The prompt keeps D2's wording, which cut restarts from 40 to 2:

- each script is introduced as "run_command with the command …";
- no line starts with `python3`;
- the prompt says that a tool named after a script doesn't exist.

### 8.3 Phase 0: CPU checks and replays

| # | Check | Bar |
| :--- | :--- | :--- |
| G1 | The background job outlives the command that started it and leaves `git status` clean. Test it in the subprocess sandbox (Kaggle CPU) and in Docker built from `Dockerfile.sandbox` (locally, with Docker Desktop running) | Survives in both; the starting call returns in under 2 s |
| G2 | Baseline time and peak memory, with 2 CPUs, for fastapi, rich, requests, httpx and two OOD-44 repositories | The map is ready within 180 s for rich, requests and httpx. For fastapi, a usable partial map by then. Peak memory under 1.5 GB |
| G3 | Coverage-based selection replayed on the 150 saved patches | Flags at least 7 of the 9 regressions in [section 2.3](#23-regressions-checkpy-never-ran-the-tests-for). A false `CHECK FAIL` on at most 1 in 20 solved patches. Selected tests run in 20 s or less at the median |
| G4 | `edit.py` replayed on every failed edit in D, D2 and D3, plus unit tests | Applies, or correctly refuses, at least 80%. A refusal always shows the closest match |
| G5 | Parser go/no-go: 20 or more `edit.py` and `repro.py` commands through the copied vLLM 0.19.1 parser. Include quotes, backticks, braces, a `]` at the start of a line, and the edit markers | No hang, and every command arrives intact |
| G6 | `locate.py` benchmark on the 129 public tasks | Top-3 file recall at least 10 points above plain grep counts |
| G7 | Toolkit tests on Python 3.12 and 3.13 | All pass |

`gonogo/compile_d.py`, copied into this experiment, checks every new bundle with the scorer's own code: it must compile and install.

### 8.4 Phases 1 to 3: GPU runs

1. **E shakedown on 3 tasks:** rich_3180, fastapi_14448 and rich_3777, one for each main mechanism. Check:
   - the installer runs and the background baseline starts in 3 of 3;
   - the map is ready before the first check;
   - the coder uses `edit.py`;
   - no restarts;
   - the time per task.
2. **E and C on 30 tasks each,** paired against D3 on `dev-set-30.txt`.
3. **EC on 30 tasks,** if both promote. Otherwise the arm that promoted runs on the swing-rich set (N9), for a second paired look.

### 8.5 Gates and mechanism checks

Experiment 02's section 7 rule stays:

- wins − losses is at least 2;
- wins are at least twice the losses;
- the mechanism checks pass;
- timing is green.

With only 6 swing tasks, a +2 earns a hold rather than proof. A +3, or a second run, makes it firm.

| Arm | Check | D3 value | Expected |
| :--- | :--- | :--- | :--- |
| E | Background baseline started | n/a | 30 of 30 |
| E | Map ready before the first `check.py` | n/a | 70% of tasks with an edit |
| E | Source edits made through `edit.py` | n/a | 80% or more |
| E | Failed edits, all routes | 24 | 10 or fewer |
| E | Calls that lost an argument | 9 | 0 |
| E | A check within 3 calls of the first edit | 15 of 29 | 90% or more (by construction) |
| E | Submitted patches that break an existing test the map covers | 3 tasks | 0 |
| E | Patches that break the package | 2 | 0 |
| E | `locate.py` in the first two calls | n/a | 70% |
| C | Repeat calls after a compaction | 32 | 16 or fewer |
| C | State line rate | n/a | 80% or more |
| C | Compactions per task | 1.07 | 1.47 or fewer |
| Both | Projected hours for 120 tasks | 9.69 | 11.0 or less (green) |

### 8.6 Timing

- **E adds:** the background job, which uses no model time; a quick check inside each edit, about 3 s; and the `locate.py` call.
- **E saves:** failed and repeated edits, and the rerun on the original code.
- **C adds** the issue's tokens to every call, and compactions come sooner.
- **Expected:** E at or below D3's 9.69 h; C a little above it.

### 8.7 Risks

| Risk | Effect | Mitigation |
| :--- | :--- | :--- |
| The model writes the heredoc wrongly | A new failure class | A tolerant parser in `edit.py`; the closest match shown; G5. If the shakedown shows the model can't use it, fall back to E with `edit_file` kept |
| The background job slows the model's own commands, or runs out of memory | Slower tasks, or a crash | Low priority (`nice`), a 300-s cap, a memory guard, a per-test timeout (pytest-timeout is in the scorer's image) |
| Flaky tests reported as new failures | The model "fixes" something that isn't broken | Rerun a failing test once before calling it new |
| The map isn't ready on large suites | No gain on fastapi | Partial maps written as tests finish; selection by name as the fallback |
| The hidden repositories have no git history | No precedent lines | `locate.py` stays useful without them |
| Six commands are too many to learn | Some go unused | Two are unavoidable: `edit.py` is the only edit route, and it runs the quick check itself. The rest are optional |
| E changes many things at once | Hard to attribute | Per-part mechanism checks and replays; an ablation later if E promotes |

### 8.8 Run budget and submissions

- **GPU:** one 3-task shakedown and three 30-task runs, about 8 to 10 h of L4×4 in all. OOD-44 comes on top, and only for the final comparison.
- **Submissions:**
  - D3 at the next free slot.
  - E or EC once promoted.
  - For the two finals, pick two bundles that fail on different tasks (idea 7).
- **Small-model bonus:** the toolkit v2 scripts check edits before they land, which may help E4B even more than 31B. An E4B variant of E is a natural follow-up, planned separately.

---

## 9. Decisions needed before building

1. Approve arms E and C (and EC), and the run budget in [section 8.8](#88-run-budget-and-submissions).
2. The Docker test (G1): can Docker Desktop be started on this machine? Otherwise G1 rests on the Kaggle CPU check and the source reading in [section 3.5](#35-facts-about-the-harness-that-the-designs-rely-on).
3. OOD-44 for the final comparison: is it worth about 4.5 h per bundle?
4. Should D3 be submitted at the next free slot?

---

## 10. New in the forum since 2026-11-05

- **756400, an audit of the public tasks.** In its sandbox, only 68 of the 129 public tasks can tell agents apart, and 5 pass with no patch at all. 24 of 163 planted broken fixes (14.7%) still passed the tests. Graph tools didn't help (47% with them, 50% without).
- **756587.** 27 fastapi tasks can't pass without `inline_snapshot` or `dirty_equals`. Our sandbox has `inline_snapshot`: fastapi_14297 is solved in every run. `dirty_equals` still needs checking.
- **756607.** A team reports a one-line prompt fix that cut lost-`old_string` calls from 4.5% to 1.2%, but doesn't share it, and scored lower on the public board with it. Arm E avoids `edit_file` altogether.
- **Leaderboard:** one team at 0.29, then a large group at 0.24.

---

## Appendix: how the numbers were made

- **Traces.** D3's results zip comes from `bomera/experiment-02-arm-d3-toolkit` version 1. It was downloaded again on 2026-11-07 (SHA-256 `7209e7f7…`, the same as the earlier copy), rendered with experiment 02's `tools/trace_to_md.py`, and condensed into one short digest per task.
- **Regressions.** Each failing hidden-test node was matched against the test functions the test patch adds or changes. Every other failing node counts as an existing test. Collection errors (exit code 2) are reported separately.
- **The time split** compares the seconds in `llm_calls/<task>.jsonl` with the agent seconds in `runs.jsonl`.
- **Section 3** used `snapshots/rich_3180.tgz`, `rich_3777.tgz` and `rich_3052.tgz` from the competition data. pytest 8.3.4, pygments and markdown-it came from `data/wheels.zip`, on macOS with Python 3.12.3. Two test modules, `test_pretty.py` and `test_syntax.py`, were skipped because `attr` and `pkg_resources` aren't installed locally.
- **The scripts.** The analysis scripts and the coverage plugin are in the session scratchpad, not in the repository. Phase 0 should copy them into `experiments/experiment-03/tools/`.
