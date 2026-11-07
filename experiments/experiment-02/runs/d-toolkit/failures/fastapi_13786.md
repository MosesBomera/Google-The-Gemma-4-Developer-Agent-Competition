# fastapi_13786: Use `401` in security classes when credentials are missing

[Full trace](../traces/fastapi_13786.md) · stopped by: 7-minute cap · 29 calls · first source edit: call 14 · `check.py` never ran · could it be won: **no**, too big for the budget

## In short

This is a large pull request:
- six security classes across three files;
- a new `not_authenticated_status_code` parameter on most of them;
- a `WWW-Authenticate` header for each scheme;
- new tests spread over many test files.

The agent understood the plan well. But at call 15 it wrote `self.model.in` inside an f-string. `in` is a Python keyword, so that line is a syntax error, and the package stopped importing. No check ever ran. The call budget ran out at 410 s, and the time cap stopped it at 420 s.

Even with no wasted calls, this doesn't fit in 29 calls and 7 minutes. Its value is what it shows about checks and wasted calls.

## What the hidden tests wanted

Many security test modules. None could be collected:

```
fastapi/security/api_key.py, line 14
    return f'ApiKey in="{self.model.in}", name="{self.model.name}"'
SyntaxError: f-string: expecting '=', or '!', or ':', or '}'
```

The model's field is `in_`, which is aliased to `"in"` because `in` is reserved.

## Where it went wrong

| Calls | What happened | Cost |
| :--- | :--- | :--- |
| 2 | One grep for all six class names at once. This is the kind of batched search the prompt asks for | |
| 3 | Read `api_key.py` | |
| 4-6, 9 | `read_file` with `filepath` set to `` fastapi/security/api_key.py`,start_line:151 ``. The model closed the path with a backtick, so the parser put the line arguments inside the path. The same call three times, then once more for `http.py` | 4 calls |
| 7, 10-11 | Worked around it with `cat` and `sed -n`, which worked | |
| 13 | 62 s of thinking before a trivial `python3 -c` that prints 401 | 62 s |
| **15** | **The breaking edit:** `format_www_authenticate_header_value` returns `f'ApiKey in="{self.model.in}"…'` | the task |
| 16 | A multi-line `python3 -c` script died in bash quoting (`/docs: No such file or directory`) | 1 call |
| 17-27 | Added the parameter to the three API-key classes one `edit_file` at a time. 2 edits failed: one old string occurred 3 times, one didn't match | 2 calls |
| 28 | `python3 -c` with a 100-line script for `http.py` and `open_id_connect_url.py`: bash quoting error again | 1 call |
| 29 | The same script as `python3 <<EOF`, at 410 s: ran with no output, unverified | |

At call 15, 14 calls and about 4 minutes remained, and the prompt says to run `check.py` after every edit.

## How to fix it within the constraints

This task can't be won. But three of these problems happen across the run, and the fixes would turn this result from "broke the package" into "incomplete":

- **F1, `edit.py` with a built-in check:** call 15 would have returned `EDIT APPLIED, CHECK FAIL: api_key.py:14 SyntaxError`. The fix is `self.model.in_`, one call.
- **F3, no multi-line `python3 -c`:** this rule would have prevented calls 16 and 28. Across the run, this kind of quoting failure cost 14 calls in 13 tasks.
- **Backtick-closed arguments** (calls 4-6 and 9): seen in this one task in the run. The go/no-go parser test (2.1) predicted this way of failing. The prompt already says *"Change something before you retry a call that failed"*, and the model retried the same call three times anyway. That rule isn't worth more prompt characters for 4 calls in 1 task out of 30.
