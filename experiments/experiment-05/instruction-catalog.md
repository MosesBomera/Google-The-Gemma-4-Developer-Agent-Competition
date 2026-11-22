# Which instructions Gemma 4 31B follows: a catalog

**Compiled:** 2026-11-22, from experiments 01–05 and the community's measurements. Written to answer one question before we build more prompt arms: *which ways of telling the model something actually change what it does?*

**Sources:**
- our own reports and traces (experiments 01–05);
- 1,487 paper-track writeups, pulled through Kaggle's search API and searched for passages that measure whether an instruction was followed (185 have such passages, 59 with numbers);
- forum threads posted since our 2026-11-15 scan;
- six top public notebooks.

Paper-track writeups are cited by topic id and title. Community figures are author-reported; one-run figures carry the usual noise. Every number below is about **behaviour**, not score. No source shows an adherence change that moved the solve rate beyond noise.

---

## 1. The short version

1. **Format is followed; timing, pacing and judgement are not.** "Write the command like this", "put scratch files in /tmp", "don't edit tests" all get followed. "Edit by call 12", "check after every edit", "at most two probes", "stop exploring after call 20" don't, in our runs or anyone's.
2. **Channels rank, weakest to strongest** (758063, *Instructions Lose to Interfaces*):
   1. a rule in the system prompt;
   2. a first-line imperative naming one tool call;
   3. a one-line message inside a tool result;
   4. the shape of the tool itself.

   The same intention moves up the ladder from ignored to followed.
3. **A template the model already runs is a carrier.** Our map command was the first call in 37 of 38 tasks across F1 and F2. Whatever its output prints is a tool result, so it sits on rung 3 of the ladder. We haven't used that yet (section 6).
4. **Limits the harness enforces work exactly as set:** the call cap, the time cap, the thinking budget, and which tools exist. The harness's own low-budget warning is the one nudge the model reliably obeys.

---

## 2. Followed

| Instruction, as delivered | Uptake | Source |
| :--- | :--- | :--- |
| A full first command to copy and fill in (F1/F2's map) | 18 of 19, 19 of 19 tasks | Ours, exp05 3.9, 3A.5 |
| "FIRST ACTION: your very first tool call must be …" (one line, names a tool call) | 74 of 74 runs; the same step as item 0 of a numbered list was skipped in 11 of 12 | 758063 |
| "Write no probe or scratch files: write_file refuses /tmp" | Refused /tmp writes 17 → 0 | Ours, exp05 3A.5 |
| "Scratch files go in /tmp" (the place, not the tool) | Followed so faithfully that it caused `write_file` to /tmp: 16 of 30 tasks (exp01), 17 calls (F1) | Ours; also 754568: scratch scripts to /tmp 20 of 20 against 0 of 25 |
| A fixed editing helper (heredoc SEARCH/REPLACE) when it is the given way to edit | 29 of 29 relevant writes | 748865, *Templates Stick, Rules Don't* |
| A command wrapper format | 98% uptake | 758505 |
| A fill-in line at the moment it applies ("Changes: 1) …" before the first edit) | The most-referenced prompt sentence in thoughts (32 references) | 758063 |
| Prohibitions at the moment they apply ("don't edit tests or test config") | Quoted in thoughts before touching config (15 references) | 758063 |
| A one-shot artefact: a requirements list; a reproduction test | 88 of 120 tasks; 194 of 210 | 756889 |
| "Reproduce the bug with a script before editing" | 20 of 23 terse tasks (no score change) | 758492 |
| One worked example of a tool format (12B) | 0 of 10 valid → 10 of 10 | 757666 |
| The harness's `budget_warning` (10 calls left; at a 28-call cap it fires at call 18) | Submits after it in 21–22 of 23 tasks (756878); library edit within 10 calls 16 of 40 against 6 of 20; voluntary submit 22 of 40 against 1 of 20 (758063). At a 40-call cap it was ignored (0 of 68 thoughts) | 756878, 758063 |
| `read_file` with both line numbers | About three reads in four; skipped in a quarter | Ours, exp04 |
| Names file before the first edit (L8) | 10 of 19, 53% (passed only partly) | Ours, exp04 3.4 |

---

## 3. Ignored

| Instruction | Uptake | Source |
| :--- | :--- | :--- |
| Edit and check in one combined command (F1) | 0 of 26 edits | Ours, exp05 3.9 |
| "Right after every edit, make one check call" (F2) | The next call ran tests after 3 of 24 edits; the model ran its own reproduce script instead (8) | Ours, exp05 3A.5 |
| "Before your first edit, at most two probe calls" (F2) | 75 probes in 19 tasks (P2: 27) | Ours, exp05 3A.5 |
| "By call 10 you must have edited source code" | Two F2 tasks made 28 calls with no edit; exp02 arm B mostly ignored it | Ours |
| "Edit by call 12" / "at call 12 with no edit, the next call must be an edit" | Edit rate 54 of 132 without, 56 of 152 with (758063); 21 of 29 against 23 of 29 (758725); median first edit 14 → 13 (750687); obeyed in 32–38% of 31B runs against 90–92% for E4B (758565) | Several |
| "No new exploration after call 20 / 25" | 41 of 49 runs past call 20 explored anyway (758063); rich_3777 read until call 35 (ours, exp02) | 758063, ours |
| `get_status` around calls 10 and 20 | 2 of 30 tasks (ours, exp02); 18 of 1,211 runs (758063); every 5 calls: 17% of runs (750683) | Several |
| A state line at the start of each thought | 1 of 484 calls (ours, C8G); 9 of 675 (758063) | Ours, 758063 |
| Keep notes in a file across summaries | Notes file touched in 1 of 32 runs | 757848 |
| Two ranges in one read command (R1) | 0 of 106 | Ours, exp04 |
| Stop rules ("call submit_patch immediately", "more checks cannot help") | 0 references in 1,327 thoughts | 758063 |
| Recovery rules ("after an edit_file error, use the Python fix script") | 6 of 236 errors (756878); ignored at the first step of all 11 recovery episodes (748865) | 756878, 748865 |
| "`old_string` must be one line" | 15% of calls | 756642 |
| "Make the edit on your next call after the warning" | 3 of 23 | 756878 |
| "Call X first" as a workflow step | Skipped in 11 of 16 (747923, 758041); `search_similar_code` first in 6 of 24 (758725); `locate` first: grep in 8 of 10 (750226) | Several |
| Ranked first grep (search several names at once) | 13 of 16 still single-name greps | 758848 |
| Call budgets for a sub-agent or role ("hand over within 10 calls") | Over 12 calls in 19 of 24 (758725); 33 of 54 (758717); 61% of tasks (760014) | Several |
| "Verify after edit" | Code ran after the first edit in 35 of 97 against 45 of 100 without | 758857 |
| Timeout prefixes (`timeout 20 …`) | 4.5% and 1.4% of commands | 758725 |
| "Batch reads" | 3 of 48 steps | 756062 |

---

## 4. Followed to the letter, purpose missed

| Instruction | What happened | Source |
| :--- | :--- | :--- |
| "Scratch scripts go to /tmp" | Followed 20 of 20; the behaviour it served, editing source before writing scripts, didn't change | 754568 |
| Scratch files in /tmp (exp01, F1) | Followed by calling `write_file` on /tmp, which the tool refuses: one lost call each time | Ours |
| A draft agent told to stop after its first edit | It handed over, but the split didn't help | 758725 |
| A locator told to locate once and stop | Went on to fix the issue itself in 16 of 40 | 750226 |
| Budget queries required in the prompt | 32 of 32 runs queried, with no reallocation of effort | 757443 |
| An unconditional "your fix is complete, call submit_patch now" in tool output | Raised submits most (45 of 100) but was believed when false | 758063 |

---

## 5. Traps: instructions that cause harm

| Trap | Effect | Source |
| :--- | :--- | :--- |
| Literal command examples written like tool calls | Malformed tool names (`call:grep`) 5% → 31% | 745143 |
| "Never do X" | Makes X more likely | 746502 |
| A line starting with `python3` in the prompt | The restart defect D2 fixed | Ours, exp02 |
| Skill scripts listed the way tools are listed | Called as tools (`outline.py`) in 2 of 3 tasks | Ours, exp02 |
| "Probe scripts go in /tmp" without saying how | `write_file` to /tmp, refused | Ours |
| `pytest … \| tail -15` | The tool reports tail's exit code, so `status: ok` even when tests fail | 760595 |
| `python3 /tmp/probe.py` | Doesn't put the repo on `sys.path`. Locally our sandbox adds /workspace through `.pth` files, so it always works here. On the scorer it relies on `pip install -e /workspace … \|\| true` (swegemma `container_setup.py`, line 516), which fails silently. **This affects F3's probe command on private repos**; the safe form is `cd /workspace && PYTHONPATH=/workspace:/workspace/src python3 /tmp/probe.py`, or an inline `python3 - <<'EOF'` heredoc run from /workspace | 760595, ours |
| Skill calls | Write a temporary `.adk_exec_*.py` file inside /workspace while they run, which a search skill can pick up | 760886 |

---

## 6. What this suggests we try

All of these change only what we're allowed to change: the prompt, and the text that commands in the prompt print.

1. **Put the guidance in the map's output (rung 3), not in the prompt (rung 1).** The map is the one template the model runs every time, and its output is a tool result arriving at the moment of decision. It could end with a fixed line such as: `echo '## next: read the top source hit with grep -n -A 40, edit it by call 10, then run the test file listed above'`. This is the candidate-list result of 758063 (reads of the right function 47 → 103 of 140 in tool output, 36 of 140 as an instruction), delivered through a command we already know gets used.
2. **Put message E into the check command's output.** Our check command can end with `echo 'If every change the issue asks for is in the diff, call submit_patch now; if something is missing, fix it first.'`. 758063 measured this conditional line doubling correct submits at replayed decision points (17 → 34 of 100), with no premature submits. This only works if the check command is run, which F1 and F2 showed it mostly isn't. So it fits best inside a command the model already runs.
3. **Make the one step we most want a FIRST ACTION line,** not a plan bullet. The map already is one, which is probably why it worked.
4. **Stop writing timing rules.** No source, ours included, shows a timing rule moving behaviour. Timing is better set by the call cap and its warning: at 28 calls the warning fires at call 18 and is acted on.
5. **Fix F3's probe command for private repos** (section 5) before any draw: run from /workspace with `PYTHONPATH`, or go back to F2's inline heredoc.
6. **Fix `| tail -15` hiding pytest failures** in our check commands: `> /tmp/t.log 2>&1; echo PYTEST_EXIT=$?; tail -15 /tmp/t.log`.

**Expectation:** every source agrees that these levers change how the agent fails, not whether it understands the bug. 758063 got correct submits doubled at decision points, but scorer50 stayed at 13–18 of 50 across all versions. Treat any of these as a cheap behaviour fix with a small chance of score, not as a route to 0.29.

---

## 7. Public notebooks

The six top public notebooks we pulled use rule-style prompts ("You MUST have edited a source file by call 14", Budget-Aware Short-Prompt, updated 2026-11-21) and report no adherence measurements. None uses messages in command output. On this question they are evidence of common practice, not of what works.
