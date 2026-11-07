# Arm D: seven failures, pinpointed

Run: [`bomera/experiment-02-arm-d-toolkit`](https://www.kaggle.com/code/bomera/experiment-02-arm-d-toolkit) version 2, bundle `cc52663a69d9`, 30 dev tasks, 12 resolved. The full step-by-step traces of all 30 tasks are in [`../traces/`](../traces/README.md). Call numbers below match the headings there. They count every call that uses the budget, including the installer's call at the start and after each restart.

## Which seven, and why

18 tasks failed. These 7 are the closest to a win, and each one fails for a different reason. I left out the tasks that no agent could win in 29 calls:

- **fastapi_15800:** 60 hidden tests for a feature the issue never describes.
- **fastapi_14448, fastapi_14962 and fastapi_14099:** large changes the hidden tests need, which the agent never got near.
- **fastapi_14482:** the issue is two lines, and the fix is deep in pydantic schema generation.

| Task | Hidden tests | Why it failed, in one line | Could it be won? |
| :--- | :--- | :--- | :--- |
| [fastapi_13713](fastapi_13713.md) | cannot import | Spent 14 calls finding where to edit; its first edit broke the import and no check ran | **Yes**, the fix is 5 small edits |
| [fastapi_9425](fastapi_9425.md) | 1 fails | Its test case didn't trigger the bug, so it concluded the code already worked | **Yes**, a one-line fix |
| [rich_3782](rich_3782.md) | 1 fails | Found the cause by call 12, then spent 14 calls on experiments and never edited | **Yes**, a small fix |
| [rich_3052](rich_3052.md) | 1 fails | Returned the user's casing instead of the matching choice; its own test checked the wrong thing | **Yes**, with 8 calls to spare |
| [rich_3472](rich_3472.md) | 1 fails | 9 of 29 calls lost to restarts, and it searched rich's own dataclasses instead of the code that prints them | **Probably**, once D2 stops the restarts |
| [rich_3535](rich_3535.md) | 1 fails | Fixed one of the regex's three problems, then submitted with 15 calls left | **Unlikely**, the main missing range needs intent the issue doesn't state |
| [fastapi_13786](fastapi_13786.md) | cannot import | A big change across 3 files; one edit wrote invalid Python and no check ran; hit the 7-minute cap | **No**, too big for the budget |

## The constraints the fixes respect

Everything here has to fit inside the bundle:
- the coder's and installer's prompts;
- the sampling settings;
- the toolkit scripts.

The model, the 29-call and 7-minute budgets, the 240-second command limit and the harness's tools stay fixed. The coder prompt is 3,982 characters in D2. The Budget-Fit ceiling is 4,677, so there is room for about 700 more characters.

**Every fix must be general.** The leaderboard tasks aren't these 30. So no fix may name a repository, a file or a solution.

## Fixes, ranked by how many of the seven they touch

Two lessons from earlier runs shape this list:
- **Arm B showed the model mostly ignores new prompt instructions.**
- **Arm D showed it does react to what a script prints.**

So the fixes that work through script output come first.

| # | Fix | Kind | Touches | Run-wide size of the problem (30 tasks) |
| :--- | :--- | :--- | :--- | :--- |
| F0 | **Command format (already in D2):** no prompt line starts with `python3`, so the model stops writing a tool call it can't close | prompt | 13713, 9425, 3472 | 40 restarts in 9 tasks, each costing a call |
| F1 | **`edit.py`: an edit command that checks its own result.** `python3 .git/g4t/edit.py PATH` with the old and new text in a heredoc. It applies the replacement once, then compiles, imports and runs the undefined-name check in the same call. It prints `EDIT APPLIED, CHECK PASS` or `EDIT APPLIED, CHECK FAIL: …` | toolkit + prompt (rewrite the Editing section, about the same length) | 13713, 13786, 3052 | 2 patches broke the package; `check.py` ran within 3 calls of the first edit in only 14 of 26 tasks |
| F2 | **`find.py TERM…`: one search for several terms.** It counts hits per term and per file, with line numbers, and says `no match for X` plainly. It always exits 0. It also tries the camelCase and snake_case form of each term | toolkit + prompt (replaces the batched-search sentence) | 13713, 9425, 3535 | 28 grep calls with no match (exit 1) in 12 tasks, often read as a broken command and retried |
| F3 | **Reproduce first, in one call.** Before editing, run the issue's own example with `python3 - <<'EOF'` and see it fail. If it passes on the unchanged code, the reproduction is wrong: re-read the issue for quoted values, flags and exact strings. Never use multi-line `python3 -c`, and never `write_file` or `edit_file` a scratch script | prompt, about 300 characters | 9425, 3782, 3472, 13786 | 14 `python3 -c` quoting failures in 13 tasks; 20 silent `python3 -c` calls in 7 tasks; 30 calls editing root scratch files in 10 tasks |
| F4 | **`check.py` names the closest existing test.** After its verdict, it prints the existing test functions that call a name from the changed code. The prompt says to copy one, change only the new input, and keep the assertion on the returned value | toolkit + prompt, about 120 characters | 3052, 3535 | Wrong patches the toolkit passed: in 7 of the 18 failures `check.py` said `CHECK PASS`, and in 2 more `finish.py` said ready |

**What to expect:** F0 to F3 together plausibly flip 13713, 9425 and 3782, and give 3472 and 3052 a real chance. That is +2 to +4 on these 30. Treat it as a hypothesis for the paired-run gate, not a promise. Each fix should go into a bundle built on D2's verdict and be kept only if it passes the gate.
