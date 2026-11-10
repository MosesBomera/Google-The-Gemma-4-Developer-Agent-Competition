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

Full hashes: B `8cd4cd2783904f4cfbaf0985813b8cf00592065352c66d78a3db1c2bca884426`, P1 `dac84181a741e156b8ed15d91591ddc9799e9f053a53095caaef520916f81597`, P2 `d630add91fc9a5624e402762f51dd7bdc642c8157840656242dedf08e265d12c`.

**P2's timing.** Experiment 01's projection for 120 tasks is (start-up + Σ min(agent_seconds, cap) × 120 / n + 30 × 120) / 3600. B's dev run hit the 7-minute cap in 2 of 30 tasks. One more minute for those adds at most 0.13 h to B's 8.86 h. If every task ran a full minute longer, the total would be about 10.9 h, still inside the 12 hours.

---

## Leaderboard

| Arm | Bundle | Submitted | Ref | Notebook | Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| P1, issue check | `dac84181a741` | 2026-11-10 12:19 UTC | `58200528` | [`bomera/experiment-03-submit-p1-issue-check`](https://www.kaggle.com/code/bomera/experiment-03-submit-p1-issue-check) version 1, from `submit-p1-issue-check.ipynb` | Pending |

P1's notebook was made with `make_submit_notebook.py p1-issue-check`, and run locally it rebuilt `dac84181a741…`. Before the push, `build_bundles.py` rehashed the committed bundle to the same value. Kaggle's output `submission.zip` hashes to `dac84181a741e156…`, also the same. It used the only slot for 2026-11-10.

How to read P1 (novel-ideas report, section 4):
- clearly above B's 9 of 58: running existing tests costs us on the hidden repositories;
- clearly below: tests help even there;
- 8 or 9: ambiguous. Either the change does nothing, or the model ignored the rule. We can't see leaderboard traces, so check compliance on a dev run.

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
