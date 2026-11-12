# Experiment 03: Results

Filled in as the plan in [novel-ideas-report.md](novel-ideas-report.md) is carried out. Decisions of 2026-11-10:
- B replaces D3 as the base;
- about 4.5 h of GPU goes to calibrating the disguised, messy dev set (B and D3 on it) before any new arm runs;
- the next two submissions go to probes P1 and P2.

---

## Bundles

`python3 build_bundles.py` checks each prompt against our prompt rules and prints these hashes.

| Arm | Bundle | Folder | What it is |
| :--- | :--- | :--- | :--- |
| B, base | `8cd4cd278390` | `bundles/b-pace/submission/` | Experiment 02's arm B, copied unchanged. Dev 10 of 30; public 0.15 (9 of 58) |
| P1, issue check | `dac84181a741` | `bundles/p1-issue-check/submission/` | B with one prompt bullet replaced: check the fix with asserts taken from the issue, run before and after the edit, and leave pytest and the existing tests unrun. Everything else is byte for byte B |
| P2, 8 minutes | `d630add91fc9` | `bundles/p2-eight-minutes/submission/` | B with `max_time_minutes` 8 instead of 7, and the prompt's budget line changed to match. Everything else is byte for byte B |
| P3, 9 minutes | `c8b18a6b59d8` | `bundles/p3-nine-minutes/submission/` | P2 with `max_time_minutes` 9 instead of 8, and the prompt's budget line changed to match. Everything else is byte for byte B. Built on 2026-11-12 after P2 drew 13 of 58 (E9) |
| P1b, no test suite | `c352a85609f0` | `bundles/p1b-no-tests/submission/` | B with the pytest step removed: after the first edit, check only that the package imports, and leave pytest and the existing tests unrun. No issue check. Everything else is byte for byte B. Built after E3 showed P1's issue check costs solves |
| C, memory | `8caf59e5ca21` | `bundles/c-memory/submission/` | B plus two prompt changes: a state line at the start of every thinking step, and the issue pinned at the end of the prompt with `{problem_description}`, so it survives compaction. Everything else is byte for byte B. Built on 2026-11-11; its submit notebook rebuilds the hash locally |
| L, change list | `45f9fd6cf468` | `bundles/l-change-list/submission/` | B plus three prompt changes aimed at E7's incomplete multi-file fixes: a change list in the thinking before the first edit (twins, aliases, other constructors, re-exports), one search for the changed names once the listed edits are done, and whole-function heredoc edits for anything longer than a few lines. The finish step checks the diff against the list. Everything else is byte for byte B |
| D3, toolkit | `8ab357e5b9ee` | `bundles/d3-toolkit/submission/` | Experiment 02's D3, copied unchanged, for the disguised-set calibration. Dev 13 of 30; public 0.13 (8 of 58) |

Full hashes: B `8cd4cd2783904f4cfbaf0985813b8cf00592065352c66d78a3db1c2bca884426`, P1 `dac84181a741e156b8ed15d91591ddc9799e9f053a53095caaef520916f81597`, P2 `d630add91fc9a5624e402762f51dd7bdc642c8157840656242dedf08e265d12c`, P3 `c8b18a6b59d8efbe09e471b400e4efdf6444ab521727359269c8afb6d9a96b6f`, P1b `c352a85609f0d1737d2ba26f2c36d4a4c5d9688315a6772f7b8caff0bdf3d367`, D3 `8ab357e5b9ee9b0d763d017b98e83a28259ab57d2452ae6bc7797cf7361e8470`, C `8caf59e5ca212b10e5b8b8b402a9ff8b124a1205ad0fa58257f987e5694606b0`, L `45f9fd6cf46868070b993b3974c626dbbb4bdc7d3614c4851619b2de411ac6ab`.

**P1b's notebooks.** `make_submit_notebook.py p1b-no-tests` wrote `submit-p1b-no-tests.ipynb`, and run locally it rebuilt `c352a85609f0…`. `make_run_notebook.py p1b-no-tests dev-set-p1-shakedown-6.txt` wrote `run-p1b-no-tests.ipynb` for the same six tasks as E3. It has not been pushed.

**P2's timing.** Experiment 01's projection for 120 tasks is (start-up + Σ min(agent_seconds, cap) × 120 / n + 30 × 120) / 3600. B's dev run hit the 7-minute cap in 2 of 30 tasks. One more minute for those adds at most 0.13 h to B's 8.86 h. If every task ran a full minute longer, the total would be about 10.9 h, still inside the 12 hours.

---

## Leaderboard

| Arm | Bundle | Submitted | Ref | Notebook | Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| P1, issue check | `dac84181a741` | 2026-11-10 12:19 UTC | `58200528` | [`bomera/experiment-03-submit-p1-issue-check`](https://www.kaggle.com/code/bomera/experiment-03-submit-p1-issue-check) version 1, from `submit-p1-issue-check.ipynb` | **0.12** (7 of 58), seen 2026-11-11 |
| P2, 8 minutes | `d630add91fc9` | 2026-11-11 about 04:29 UTC | `58224845` | [`bomera/experiment-03-submit-p2-eight-minutes`](https://www.kaggle.com/code/bomera/experiment-03-submit-p2-eight-minutes) version 1, from `submit-p2-eight-minutes.ipynb` | **0.22** (13 of 58), seen 2026-11-12 |
| P3, 9 minutes | `c8b18a6b59d8` | 2026-11-12 06:18 UTC | `58263479` | [`bomera/experiment-03-submit-p3-nine-minutes`](https://www.kaggle.com/code/bomera/experiment-03-submit-p3-nine-minutes) version 1, from `submit-p3-nine-minutes.ipynb` | Pending |

P2 went the same way. `build_bundles.py` rehashed the committed bundle to `d630add91fc9…` before the push, and Kaggle's output `submission.zip` hashed to `d630add91fc9a562…`. It used the only slot for 2026-11-11. It is a single change from B, so its score against B's 9 reads directly: above, the 7-minute cap costs tasks on the hidden set; 8 or 9, the cap isn't what holds us back.

P1's notebook was made with `make_submit_notebook.py p1-issue-check`, and run locally it rebuilt `dac84181a741…`. Before the push, `build_bundles.py` rehashed the committed bundle to the same value. Kaggle's output `submission.zip` hashes to `dac84181a741e156…`, also the same. It used the only slot for 2026-11-10.

How to read P1 (novel-ideas report, section 4):
- clearly above B's 9 of 58: running existing tests costs us on the hidden repositories;
- clearly below: tests help even there;
- 8 or 9: ambiguous. Either the change does nothing, or the model ignored the rule. We can't see leaderboard traces, so check compliance on a dev run.

**P1 drew 7 of 58, two below B's 9.** By the rule above that reads as tests helping even on the hidden repositories, but E3, run after the rule was written, shows a confound. P1's issue check turned into reproduction loops that cost solves on dev: 1 of 6 against B's 3 on the same tasks. Two tasks on 58 is also within draw-to-draw noise, since experiment 01's bundle drew both 8 and 9. So P1 doesn't settle whether running the existing tests helps. P1b, B with only the pytest step removed, is the clean test of that.

**Decision, 2026-11-11: P1b won't take a slot.** Public-leaderboard gaps of 1 or 2 tasks are within noise (one standard error is about 2.7 of 58 tasks), so a probe that small can't be read there. Slots now go to candidates that pass a paired check on a larger, more varied set: dev-30 plus OOD-45, 74 tasks.

**P2 drew 13 of 58, four above B's 9.** It is our best score and the first to leave the 7-to-9 band. By the reading written before the result, the 7-minute cap costs tasks on the hidden set. E9 weighs that against luck and looks at where the minutes go.

**P3, 9 minutes, takes the slot for 2026-11-12.** It is one change from P2, to test whether more time keeps paying on the hidden set. `make_submit_notebook.py p3-nine-minutes` wrote `submit-p3-nine-minutes.ipynb`, and its cells, run locally, rebuilt `c8b18a6b59d8…`. On Kaggle (version 1, CPU), the notebook's output `submission.zip` hashed to `c8b18a6b59d8efbe…`, also the same. It used the only slot for 2026-11-12.

How to read P3, written before the result. One draw's noise is about 1 to 2 tasks (E9), and P2 drew 13:
- **15 or more:** more time keeps paying. The next step is to buy time per step, such as lighter thinking, before trying 10 minutes, because of the 12-hour limit.
- **12 to 14:** no clear gain beyond 8 minutes. P2 stays the base, and new arms stay at 8.
- **11 or fewer:** doubt on P2's 13. Resubmitting P2 unchanged comes next.
- **No score, or a timeout error:** the 9-minute run broke the 12-hour limit, so 8 minutes is our ceiling. It also means P2's run came within about 25 minutes of the limit, so nothing added to P2 can make runs longer.

---

## CPU experiments

### E1. How fast the coder reaches the file the fix changes (D3's dev run)

`tools/mem_meter.py` was run on D3's 30-task run (experiment 02, `bomera/experiment-02-arm-d3-toolkit` version 1), counting the coder's calls without the installer call. A file counts as reached when a call names it: a read, an edit, or a command such as a grep on that one file.

- The coder reached a file that the reference patch changes in 29 of 30 tasks. The median was call 2. It got there at call 1 in 6 tasks, and by call 3 in 22.
- The issue names that file in only 3 tasks. Of the other 27, the coder went straight to it without searching in 4 (rich_3782, rich_3180, rich_2725, rich_3882), and reached it right after one search in 14 more.
- Finding the file isn't where D3 loses on dev. 11 of its 17 failures had reached the right file by call 2.
- **What it means for M1.** On dev, a ranked first search could save at most about one call in most tasks. M1's case rests on private repositories being harder to search, and only the disguised set can show that. This is its baseline: if the first touch moves from call 2 to call 5 or later on disguised copies, finding the code is the bottleneck M1 targets. If it stays near call 2, M1 drops down the list.

### E2. Disguised-set prototype on three rich tasks

`tools/disguise.py` renames the project everywhere, in the code, the tests, the issue and both patches. It applies a fixed set of whole-word replacements line by line (`rich` → `tessel`, `Rich` → `Tessel`, `Textualize` → `Acmeware`, the author's name), so every hunk stays valid. It also:
- removes 133 identifying files (READMEs in 15 languages, changelog, docs, licence, CI config) and drops any patch hunks for them;
- squashes the 3,863-commit history to one neutral commit;
- sets the repo to `acmeware/tessel` and the IDs to `tessel_NNNN`.

`tools/validate_disguise.py` applies the test patch, runs the test files it touches, applies the reference fix and runs them again, on the original and the disguised copy. It uses a clean Python 3.13 venv without rich installed, so a missed rename can't quietly load the real package.

| Task | Fail to pass | Before the fix | After the fix | Same outcomes as the original | Imports of `rich` left |
| :--- | ---: | :--- | :--- | :--- | :--- |
| tessel_3052 | 1 | 6 pass, 1 fail | 7 pass | Yes | None |
| tessel_3180 | 4 | 110 pass, 4 fail | 114 pass | Yes | None |
| tessel_3777 | 1 | 98 pass, 1 fail | 99 pass | Yes, after one rule | None |

- **One rule was needed.** rich's SVG export hashes its title, which defaults to `"Rich"`, into every element id, and `test_console.py` stores the expected ids. Two strings are therefore left as they are: `title: str = "Rich"` in the source and `>Rich</text>` in the expected SVG. Those are the only 3 mentions of Rich left in the repository.
- **Still to do:**
  - plant the messy conditions;
  - extend the alias maps to fastapi, requests and httpx;
  - give the run notebook a disguised mode, so its `check` mode can validate all 30 tasks in the scorer-like sandbox on Kaggle CPU. That mode needs an alias-to-original map for `OWN_PACKAGE`, `ONLY_FOR` and `CALIBRATION`, and must keep the real package out of the test environment.

### E3. P1 on six dev tasks: is the rule obeyed, and what does it cost?

Run on 2026-11-10 as `bomera/experiment-03-arm-p1-issue-check` version 1, on L4×4, with `dev-set-p1-shakedown-6.txt`: six tasks where arm B ran pytest. B solved 3 of them. vLLM started in 376 s, the agent averaged 264 s per task, and the projection is 9.92 h. `tools/p1_compliance.py` counts the calls. Its detection of edits and checks is approximate, so the notes below come from reading the call lists.

| Task | P1 | B | pytest runs, P1 / B | First edit, P1 / B | What P1 did |
| :--- | :--- | :--- | :--- | :--- | :--- |
| fastapi_15030 | No | No | 0 / 3 | 4 / 9 | Wrote a scratch test file in the workspace, then rewrote it 7 times (calls 7 to 13) |
| fastapi_9555 | **No** | Yes | 0 / 2 | 19 / 9 | Ran 2 reproduction attempts first; several `read_file` calls with the line range inside the path; then 9 checks in all, a stray `repro.py`, and the time cap |
| rich_3535 | No | No | 0 / 1 | 8 / 12 | |
| rich_3052 | No | No | 1 / 1 | 9 / 4 | |
| requests_7205 | Yes | Yes | 0 / 1 | 3 / 8 | |
| httpx_3672 | **No** | Yes | 0 / 1 | 20 / 16 | 3 reproduction attempts before its first edit, then the call cap mid-fix |

- **The pytest ban was obeyed:** pytest ran in 1 of 6 tasks, against 6 of 6 for B.
- **The issue check turned into reproduction loops.** It was rewritten or rerun many times, and in two tasks it pushed the first edit past call 19.
- **P1 solved 1 of 6, against B's 3.** It lost fastapi_9555 and httpx_3672. All five earlier 30-task runs solved both (experiment 01, B, D, D2, D3), so the losses are unlikely to be noise.
- **What this means for P1's leaderboard score.** P1 changes two things, and the issue check has a cost we can now see. A lower score most likely reflects that cost, not that tests help. A score at or above B's 9 would point the other way: it would suggest the ban helps on the hidden repositories enough to cover the check's cost.
- **A cleaner probe, P1b:** ban pytest only, and keep B's import check after the edit, with no reproduction step. It is a single change. The same lesson applies to M-ideas: an open-ended reproduction step costs calls unless a tool bounds it, which is what brainstorm idea N5 (`repro.py`) was for.

### E4. Can a run_command call leave a job running in the background? (G1 for M2)

M2 runs the repository's existing tests in the background from the first call, so that later calls can tell pre-existing failures from new ones without spending a call's wait on the suite. That only works if a job started by one call outlives it. `tools/bg_job_check.py` tests this against exact copies of swegemma 0.2.11's two command runners:
- **Docker**, the README's default backend and very likely the scorer's: `exec_run` of `timeout -k 5s T /bin/bash -c CMD` in a `python:3.13-slim` container running `sleep infinity`, with no network, 4 GB and 2 CPUs;
- **subprocess**, which our Kaggle dev runs use because notebooks have no Docker: `Popen` with `start_new_session=True`, then `os.killpg` of the call's process group in `finally`, after every call, not only on timeout. The test runs it inside a Linux container.

Each case is one call that starts a job which sleeps 4 s and then writes a marker. A second call checks for the marker 6 s later.

| How the job is started | Docker: call time, job finished | subprocess: call time, job finished |
| :--- | :--- | :--- |
| `&`, output not redirected | 2.0 s, yes | 4.0 s (waits for the job), yes |
| `&`, output redirected | 0.03 s, yes | 0.0 s, **no** |
| `nohup`, redirected | 0.03 s, yes | 0.0 s, **no** |
| `setsid`, redirected, call returns at once (run twice) | 0.03 s, yes | 0.0 s, **no** (both times) |
| `&`, redirected, then the call times out | 2 s timeout, no | 2 s timeout, no |
| `setsid`, then the call times out | 2 s timeout, yes | 2 s timeout, yes |
| `setsid`, then the call waits until the job has written its pid | 0.08 s, yes | 0.05 s, yes |
| Python `subprocess.Popen` with `start_new_session=True` | 0.06 s, yes | 0.03 s, yes |
| A unittest run (3 s test) under `setsid`, call returns at once | 0.03 s, yes, rc=0 | 0.0 s, **no** |

- **G1 passes, with one condition.** A background job survives in both sandboxes if it leaves the call's process group before the call returns. Two launches do that reliably and return in under 0.1 s: `setsid` followed by a short wait for the job's pid file, or `Popen` with `start_new_session=True`, which returns only after the child has called `setsid()` and exec'd.
- **The two backends disagree.** Docker is lenient: any redirected `&` job outlives a normal call, and only a timeout kills jobs that are still in the call's group. The subprocess backend kills everything in the group as soon as the call ends. Plain `setsid ... &` loses the race: bash exits, and the runner's `killpg` arrives before the child has called `setsid()`. A launch that works in Docker can therefore silently fail in our dev runs, so M2 has to use a race-free launch, or dev will mismeasure it.
- **What M2 must also handle:**
  - the job shares the container's 2 CPUs with the coder's own commands;
  - logs and caches must stay out of `/workspace`: write to `/tmp` and pass `-p no:cacheprovider`, or the patch picks up stray files;
  - a suite started at call 1 is still running when the first edit lands, so the baseline must run on a copy of the base commit, not on the live workspace;
  - the prompt rules exclude double quotes and brackets, so the launch command must be written with single quotes only;
  - if the scorer runs Docker under gVisor, which a comment in `docker.py` mentions, process sessions should behave the same, but this was not tested.

### E5. The disguised, messy dev set: all 30 dev tasks

Built on 2026-11-10 from `dev-set-30.txt`. `dev-set-disguised-30.txt` lists the new IDs. The run notebook's disguised mode reads `disguised/disguised-tasks.jsonl` and `disguised/snapshots/`, both uploaded with the inputs dataset. The snapshots, 61 MB, are not in git; the task files, reports and `disguised/validation.jsonl` are. To rebuild:

```
python3 -I tools/disguise_all.py dev-set-30.txt SNAPSHOTS_DIR ../../data/tasks.jsonl disguised dev-set-disguised-30.txt --mess
python3 -I tools/validate_all.py SNAPSHOTS_DIR ../../data/tasks.jsonl disguised dev-set-30.txt OUT.jsonl
```

| Original | Alias repo | Task prefix | Tasks | Text files renamed (median) | Files removed (median) |
| :--- | :--- | :--- | ---: | :--- | ---: |
| fastapi/fastapi | northwind/quickserve | quickserve | 16 | 979 of 1165 | 1375 |
| Textualize/rich | acmeware/tessel | tessel | 11 | 180 of 393 | 133 |
| psf/requests | harbor/fetchkit | fetchkit | 2 | 46 of 70 | 51 |
| encode/httpx | meridian/netio | netio | 1 | 28 of 54 | 20 |

**What each task gets** (`tools/disguise.py`):
- the project's names replaced everywhere, in file paths and contents, and in the issue, hints and both patches;
- READMEs, changelogs, docs, licence and CI config removed (fastapi's `docs/` is most of its removals);
- the git history squashed to one commit by a neutral author;
- with `--mess`, three planted test modules that no graded test touches:
  - `tests/test_legacy_integration.py` fails at import, on a recorded-cases module that was never committed;
  - `tests/test_remote_endpoints.py` needs the network, so it fails offline;
  - `tests/test_stress.py` takes 40 s.

A whole-suite pytest run therefore stops at a collection error. With `--continue-on-collection-errors` it also meets an offline failure and spends 40 s more (rich_3052: 44 s in total).

**Rules added while scaling from the 3-task prototype.** Each was found by the leftover scan or by reading the output:
- requests: the tagline Python HTTP for Humans, and the test class `TestRequests`;
- httpx: the `ahttpx` package that this snapshot ships next to `httpx`, the author's `tomchristie` address, and `encode.io`;
- fastapi: `TIANGOLO_COM` and the plural `FastAPIs`;
- rich: `richtheme`, and names right after an ANSI colour code. rich's stored card output has `\x1b[1;35mRich`, so without that rule the disguised source printed Tessel while the expected output still said Rich. That would have been a test failure in the disguised copy only.

The leftover scan now also catches names glued to other letters, except a few English words such as enrich and richer.

**Checks, all 30 of 30:**
- **No original name left:** the scan finds 0 lines in every task.
- **Sound git repositories:** `git fsck --full` is clean, the working tree is clean, and HEAD is the task's `base_commit`. The first build hit a race: git's automatic gc ran in the background after the big squash commit and repacked `.git` while the tarball was being written. That crashed fastapi_14099 and could have silently corrupted others, so `disguise.py` now sets `gc.auto 0` and the set was rebuilt from scratch.
- **Grading unchanged:** `tools/validate_all.py` runs each task in its own `python:3.13-slim` container, comparing original and disguised copies in the same venv. Every graded test has the same outcome in both, before and after the reference fix. Every task has at least one test that fails, or can't be collected, before the fix and passes after it. Nothing imports the original package. The venv comes from PyPI, capped at the newest version of each package in the competition wheelhouse (`tools/scorer-constraints.txt`), plus pytest-timeout and typer as the scorer image has them.

**Fixes to the validator on the way, none of them renaming bugs:**
- src-layout repos (requests, httpx) need `src` on the path, as the run notebook's `00_src.pth` gives them;
- each run gets its own `TMPDIR`, because requests' zipped-path test reuses a file it extracted to `/tmp`;
- parametrized test ids that embed the checkout path are normalised;
- a test that can't be collected before the fix counts as failing.

**The Kaggle check passes: 0 of 30 resolved by the no-op patch, 30 of 30 by the reference patch.** This is the run notebook's check mode, in the scorer-like sandbox with the scorer's wheels, as `bomera/experiment-03-arm-b-pace-disguised` on CPU. Its summary is in `disguised/kaggle-check.txt`.
- **Version 1 failed all 11 tessel tasks with `No module named 'rich'`.** The other 19 passed. inline-snapshot's pytest plugin, which loads in every run, imports rich. In the original rich tasks the workspace's own rich satisfies that import, but the disguised mode had kept the real rich wheel out.
- **The fix is also closer to the scorer.** For a private repository, the scorer's base environment holds every competition wheel except the repo's own, and rich, fastapi, requests and httpx are all in the wheelhouse. So an alias repo now leaves out only its alias package, and the original package is installed like any other library. The local validator had already shown that no disguised file imports an original name.
- **Version 2 passed every task.** Each graded file's pass and fail counts match the originals' check runs.

**Not covered yet:**
- **Graph tools.** The harness finds graphs by repo and base commit, so disguised tasks have none. B and D3 declare no graph tools.
- **Recognising the API.** Renaming removes names, not the API's shape: `Depends`, `APIRouter` and `Console` still look like what they are. The set tests recall by name, not recognition of the design.

### E6. Calibration: B and D3 on the disguised set

Pushed on 2026-11-10 on L4×4, each with `dev-set-disguised-30.txt`:
- B as `bomera/experiment-03-arm-b-pace-disguised` version 3;
- D3 as `bomera/experiment-03-arm-d3-toolkit-disguised` version 1.

Both bundles are unchanged from the ones that scored on the leaderboard.

**What we are calibrating against:**

| Arm | Original dev set | Leaderboard |
| :--- | :--- | :--- |
| B | 10 of 30 (33%) | 9 of 58 (15.5%) |
| D3 | 13 of 30 (43%) | 8 of 58 (13.8%) |

The dev set overstates both arms by 2 to 3 times, and it ranks them the wrong way round.

**How to read the result, written before it arrives.** With 30 tasks, one standard error at 15% is about 2 tasks.
- **Both arms at 7 of 30 or fewer, and B no more than 1 task below D3.** The disguised set reproduces the leaderboard level, and it is our proxy from now on: changes get judged on it, not on the original set.
- **Both arms still at 9 or more.** Renaming and planted tests don't explain the gap. The hidden set differs in some other way: harder tasks, other repo types, or environments that break the graded tests themselves. The next step is then to look elsewhere, for example at task difficulty or the time cap, not to tune on this set.
- **In between, or the arms split** (one drops and the other doesn't): read it per mechanism from the traces before concluding anything. Mechanisms to check:
  - did the coder find the file it needed to change (`tools/mem_meter.py` with `disguised/disguised-tasks.jsonl`);
  - how often it ran the whole suite and met the planted collection error;
  - whether D3's toolkit scripts hit anything the renaming changed;
  - time and call caps.

The set separates recall by name from everything else, but not renaming from the planted tests: both are in every task. If the level drops, a follow-up run without `--mess` would split the two.

**Result: both arms kept their dev level.** B solved 10 of 30 and D3 11 of 30. Under the rule above, this is the second case: renaming and the planted tests don't explain the gap to the leaderboard.

| Task | B original | B disguised | D3 original | D3 disguised |
| :--- | :--- | :--- | :--- | :--- |
| fastapi_9425 | No | **Yes** | Yes | Yes |
| rich_3782 | No | No | Yes | **No** |
| rich_3676 | No | No | Yes | **No** |
| rich_3067 | Yes | **No** | Yes | Yes |
| The other 26 | Same in all four | | | |
| **Total** | **10** | **10** | **13** | **11** |

- **B:** kept 9, lost 1, gained 1. **D3:** kept 11, lost 2, gained 0. Across both arms, 4 tasks went from solved to unsolved and 1 the other way. That is within noise (sign test p ≈ 0.38).
- **Rich lost the most:** 3 of the 4 losses are rich tasks. A small loss of name recall on rich is possible, but it is far too small to explain a 2 to 3 times gap.
- **Ranking:** D3 still edges B, as on the original set, while the leaderboard has B ahead (9 against 8). With one task in it, neither ranking means much.
- **The planted tests were barely met.** B ran pytest in 17 tasks and D3 in 7, but both mostly run single test files. B met the planted collection error in 3 tasks (quickserve_15030, 9555 and 15661) and D3 in 1 (quickserve_14448). Three of those four tasks also failed on the original set, and B solved quickserve_9555 anyway. So this run tests renaming well and the broken-suite idea weakly: the planted failures sit in separate files that these arms rarely run.
- **Timing:** B averaged 245 s per task and D3 265 s. Each hit the 7-minute cap in 4 tasks, and reached its call cap in 13 and 14 tasks respectively.

**What this rules out, and what is left:**
- **Ruled out:** memorised names. The model does as well on a renamed, history-free, docs-free copy of these repositories as on the originals. The leaderboard gap is not name recall.
- **Not tested well:** broken environments around the graded tests. Our planted failures sat where these arms don't look, so this stays open.
- **Left to explain the gap:**
  - the hidden tasks may be harder: bigger changes, more files, less specific issues;
  - the hidden repositories may be of other kinds, such as applications rather than libraries, which need different exploration;
  - the scorer's conditions may differ: the time cap, start-up, or concurrency.
- **The disguised set is not a better proxy.** It tracks the original set, not the leaderboard, so it can't replace leaderboard probes for judging changes.


### E7. Why tasks fail: 94 unsolved task runs, classified

`tools/failure_taxonomy.py` classifies every unsolved task in the five 30-task runs that kept their patches and the grader's output: D, D2, D3, B-disguised and D3-disguised. That is 150 task runs, 56 solved and 94 not. Per-task rows are in `runs/taxonomy/unsolved-150.csv`. Experiment 01's and B's original runs kept only summary metrics, so they are not in it.

**Where the patch went** (test files left out on both sides):

| | Task runs | Share |
| :--- | ---: | ---: |
| Some, but not all, of the files the reference fix changes | 37 | 39% |
| All of them, but the graded tests fail | 27 | 29% |
| No patch | 16 | 17% |
| None of them | 14 | 15% |

- **The incomplete patches miss real code, not docs.** In 35 of the 37, the missed files include package source, about 3 source files per case.
- **How the graded tests failed:** wrong behaviour (assertions) in 43 runs, interface (a missing name, import, attribute or signature) in 31, broken code in 4.
- **What ended the run:** the coder submitted in 40, the call cap in 38, the time cap in 16.

**Solve rate falls steeply with the size of the fix:**

| Reference fix | Solved |
| :--- | :--- |
| 1 source file | 48 of 85 (56%) |
| 2 source files | 3 of 40 (8%) |
| 3 or more | 5 of 25 (20%) |
| 10 changed lines or fewer | 42 of 60 (70%) |
| 11 to 40 | 9 of 35 (26%) |
| 41 to 150 | 5 of 25 (20%) |
| More than 150 | 0 of 30 (0%) |

- **Big fixes run out of budget before they're complete.** Of the 50 unsolved runs on fixes over 40 lines, 33 ended at a cap (20 call cap, 13 time cap) and 28 had changed only some of the files.
- **Small fixes fail on behaviour.** The 18 unsolved runs on fixes of 10 lines or fewer mostly reached the right files and got the behaviour wrong (12).
- **Some tasks can't be solved from the issue alone.** 3 of the 30 dev tasks (fastapi_14962, 15030 and 15800) have tests that import example files from `docs_src` that the reference fix adds.

**Fix sizes by task set:**

| Set | Tasks | Median changed lines | 10 or fewer | More than 40 |
| :--- | ---: | ---: | ---: | ---: |
| Public 129 | 129 | 12 | 47% | 27% |
| Dev-30 | 30 | 26 | 40% | 37% |
| OOD-45 | 45 | 6 | 71% | 2% |

**What this means:**
- **The biggest losses don't depend on the repository.** Budget runs out on large changes, multi-file changes are left incomplete, and the coder doesn't match the interface the tests expect. A fix for those should carry over to private repositories.
- **OOD-45 is mostly small fixes, so it can't measure the large-change failure.** It still checks that a change doesn't hurt small fixes across 17 other repositories.
- **The unused public tasks can measure it.** Outside dev-30 there are 21 public tasks with fixes over 40 lines and no example-file coupling (fastapi 11, rich 10), and 27 with 11 to 40 lines. E6 showed that knowing the project's name doesn't help the model, so using public tasks is fair.
- **Only a guess:** the leaderboard's 15% would fit hidden tasks that are larger than dev-30's. Our solve rate on fixes over 40 lines is 9%.

### E8. The large-fix set: B, C and L (in progress)

`dev-set-large-48.txt`: the 48 public tasks outside dev-30 whose reference fix changes more than 10 lines, without example-file coupling (E7). That is 27 fastapi, 18 rich and 3 requests tasks, 21 of them over 40 lines. It is where E7 says we lose most, so it is where a fix for those losses should show.

**Plan:**
- check mode on CPU first;
- then B as the baseline, and arms C and L, each on L4×4 (about 3.5 h each);
- OOD-45 only for the finalists, as a check that small fixes in other repositories don't get worse.

**The check left 37 sound tasks** (`bomera/experiment-03-arm-b-pace-large` version 1, CPU). The no-op patch resolved 2 of 48 tasks and the reference patch 39 of 48. All 11 problems come from the environment, so those tasks are dropped instead of tuning the environment around them, which would mean guessing at the scorer's setup:
- **resolved without a fix:** fastapi_14851 and fastapi_14077;
- **coloured output from a newer Pygments:** rich_4070, rich_3130 and rich_3064;
- **async tests with no async pytest plugin installed:** fastapi_15785, fastapi_15763 and fastapi_15745;
- **a required test that never runs:** fastapi_14186 and rich_3486;
- **an expired test certificate:** requests_6757.

`dev-set-large-37.txt` holds the rest: 21 fastapi, 14 rich and 2 requests tasks, 15 of them over 40 lines.

**OOD-45 is ready for the finalists.** The run notebook's OOD-45 mode (`dev-set-ood45-44.txt`, `make_run_notebook.py`) runs the dataset's own `tools/ood45_harness.py`, read in full before use, with the original statements (g2). Its check mode on CPU, `bomera/experiment-03-arm-b-pace-ood45` version 1, resolved 0 of 44 tasks with the no-op patch and 44 of 44 with the reference patch, taking 31.7 s per task to grade. Four editable installs failed, which the harness expects for repos whose project is not at the root (kedro-viz). Its importability check passed, and every task graded correctly.


**Runs.** On 2026-11-11, B (`bomera/experiment-03-arm-b-pace-large` version 2) and C (`bomera/experiment-03-arm-c-memory-large` version 1) started together at about 09:56. C was cancelled at 10:36 to fit the weekly GPU quota: about 3 h 57 min were left, and two runs of about 3.2 h each would have used it up before either saved its results. B was then cancelled at 10:41, because only about 2 h of quota were left and it needed about 2.5 h more. The run notebook writes its results only at the end, so a run cut off by the quota saves nothing. All of E8 waits for the quota to reset. The three notebooks are built, and the set's check is done. Lesson: concurrent sessions each count against the quota, so runs go one at a time unless the remaining quota covers all of them.

**How to read E8, written before any result.** Comparisons are paired: the same 37 tasks for each arm against B. One standard error of a paired difference here is about 2 to 3 tasks.
- **Promote** a candidate to the OOD-45 check if it beats B by 3 or more tasks net (wins minus losses), and its mechanism shows in the traces:
  - **L:** fewer unsolved patches that cover only some of the reference fix's files (`tools/failure_taxonomy.py`), and no rise in call-cap stops;
  - **C:** fewer interface failures, and compactions per task no more than 1.5 times B's.
- **Drop** it if the net difference is 0 or negative, or if it is positive but the mechanism doesn't show.
- **Run on more tasks** if it beats B by 1 or 2: rerun on dev-30 to pool with this result.
- **Before a slot,** a promoted candidate must not lose to B on OOD-45 by more than 2 tasks net.

### E9. Why P2 drew 13 of 58

**The result.** P2 is B with `max_time_minutes` 8 instead of 7, and the prompt's budget line changed to match. It drew 13 of 58. Every 7-minute bundle we have submitted drew 7 to 9: experiment 01 drew 8 and 9, D3 8, B 9 and P1 7.

**Is it luck? Probably not, though one draw can't settle it.**
- Our runs repeat closely at temperature 0.2. Paired dev runs differ on 1 to 3 tasks in 30, even between different bundles (`tools/paired_noise.py`): D3 against D3 disguised 2, B disguised against D3 disguised 1, D2 against D3 3, D against D2 4. Scaled to 58 tasks, one draw varies by about 1 to 2 tasks (standard deviation), and a difference between two draws by about 1.4 to 2.8.
- Our five 7-minute draws agree: they span 7 to 9, with a standard deviation of 0.8.
- On those figures, a gap of 4 or more from luck alone has a chance of about 1 in 10 at the noisiest estimate and about 1 in 150 at the tightest.
- A caution from the forum (topic 757588): a public 0.24 bundle, resubmitted unchanged, drew 0.17, a drop of 4 tasks. Published scores are likely the best of several tries, so that gap mixes noise with selection, but it shows that 4-task swings happen.
- Support from outside our lineage: the public notebook that drew 0.22 with four config files has P2's budget, 28 calls and 8 minutes at temperature 0.2, with a different prompt and a thinking budget of 4096. On 2026-11-10, 0.22 was also the most common top score, held by 74 teams. Two unrelated prompts with 8 minutes both reach 13. Five of ours with 7 minutes all stay at 7 to 9.

**Where the minutes go.** B's disguised run kept per-call logs (`tools/time_split.py`):
- Model generation is 97% of agent time: 7,023 s of 7,244 across 30 tasks. Tool commands take seconds, apart from one planted slow test (124 s). So the time cap is, in effect, a cap on how much the model writes.
- The runs that hit the cap are the heavy-thinking ones. They took 12 to 33 s per model call, with 394 to 1,126 output tokens per call, against 4 to 10 s for the rest.
- Output runs at about 30 to 35 tokens per second, so one more minute buys about 2,000 output tokens. For a run like those, that is 4 to 6 more calls.

**Why dev didn't predict it.** On dev the cap rarely matters:
- B hit it in 2 of 30 original tasks and 4 of 30 disguised ones.
- No solved run ended after 325 s.
- The four capped disguised runs were far from a fix: two patched the wrong files, and two covered only some of the reference fix's files.

So on dev, an eighth minute would add perhaps 0 or 1 solves in 30. For P2 to gain 4 on 58 hidden tasks, the cap must bind far more often there.

One measurement points that way. Renaming the dev repositories left solves unchanged (E6), but it lengthened runs:
- B's mean agent time rose from 233 to 245 s, and D3's from 257 to 265 s;
- both doubled their share of runs at the cap, from 7% to 13%.

Less familiar code means more thinking per step. The hidden repositories are less familiar still.

It also fits an earlier puzzle. The arms that do more work per task did as well as B or better on dev, but worse on the leaderboard: D3, with 36 calls and its toolkit, drew 8, and P1, with its issue check, drew 7. If hidden runs are short of time, extra work per task doesn't get finished.

**What we can't tell.** Kaggle reports only the total, and it doesn't record when scoring finished, so the hidden runs' timing can't be measured. Whether the four tasks were won in the eighth minute, or partly by luck, stays open. A second draw of an 8-minute bundle would narrow it.

**What it changes.**
- The time budget is the one lever with leaderboard evidence behind it. It doesn't depend on the repository, so it should carry to the private half better than prompt rules.
- DH1 Sprint's 6-minute cap goes the wrong way (dark-horse report). New arms build on P2's 8 minutes.
- A 9-minute cap would test whether more time keeps paying, at some risk to the 12-hour limit. The limit allows a mean of about 327 s per task: 12 h, less 1 h of grading and about 0.1 h of start-up, over 120 tasks. P2's run fit under it. One more minute adds at most 60 s times the share of runs at the cap. With 20% at the cap, that is 12 s per task, or about 25 minutes over the whole run. The run fails only if P2 was already that close to the limit.
