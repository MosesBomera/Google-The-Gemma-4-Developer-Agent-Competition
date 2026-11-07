# fastapi_9425: Allow `None` as the return type for bodiless responses

[Full trace](../traces/fastapi_9425.md) · stopped by: call budget · 29 calls · first source edit: call 28 · could it be won: **yes**, a one-line fix

> `trace_metrics.py` reports the first edit as call 21. That call wrote `reproduce_issue.py`, which ended up in the patch, so it counts as source. The real source edit is call 28.

## In short

The issue says: *"If the return annotation of the route function is exactly `"None"`, return `None` … This allows the status code `204 No Content`."* The quotes matter. The bug only shows up with a **string** annotation, as you get under `from __future__ import annotations`.
- The agent tested a plain `-> None` and no 204 status. That case already works.
- So it concluded there was no bug, and made an edit that changes nothing.
- At call 28 it even wrote *"exactly "None" might mean the string "None"? No, that doesn't make sense."*

## What the hidden test wanted

`tests/test_return_none_stringified_annotations.py::test_no_content` defines a route with `status_code=HTTPStatus.NO_CONTENT` and a stringified `None` return annotation:

```
fastapi/routing.py:514: AssertionError: Status code 204 must not have a response body
```

The string `"None"` is evaluated to `NoneType`, which is truthy. So `response_model` is set, and the 204 assertion fires. The fix is to map an annotation that evaluates to `NoneType`, or the string `"None"`, to `None` in `get_typed_return_annotation`.

## Where it went wrong

| Calls | What happened | Cost |
| :--- | :--- | :--- |
| 2, 4, 6, 8, 17 | `grep` with no match (exit code 1, shown as `CommandError`). At call 3 it read this as "the grep failed", and it searched for `get_type_hints` twice (calls 4 and 8) | 5 calls |
| 5, 7 | Restarts after a `python3 .git/g4t/outline.py` tool call it couldn't close | 2 calls |
| 10-16 | Good path: `outline.py routing.py`, then `APIRoute.__init__`, then `get_typed_return_annotation`, then `get_typed_annotation`. By call 16 it had read the exact function to change | |
| 18-20 | Side trip into `lenient_issubclass` and `_compat.py` | 3 calls |
| **21** | **Its test case:** `def endpoint() -> None` with no `from __future__ import annotations` and no `status_code=204`. It prints `response_model: None`, so "it already works" | the task |
| 22-25 | More checks of the same wrong case. Calls 23 and 24 were a one-line `python3 -c "def foo() -> None: pass; print(...)"`, where the `print` is inside the function body, so nothing printed. Same command twice | 4 calls |
| 26-27 | Greps, while stuck | |
| 28 | `if annotation is inspect.Signature.empty or annotation is None:`, which changes nothing, since `None` already returned `None` | |
| 29 | `check.py`: `CHECK PASS`, 16 unrelated tests. `finish.py` was refused, so the scratch files `check_anno.py` and `reproduce_issue.py` stayed in the patch | |

## How to fix it within the constraints

- **F3, reproduce first, and treat a passing test case as the warning sign.** The issue names the symptom: status 204 with a `None` return.
  - A test case with `status_code=204` and a plain `-> None` *passes* on the unchanged code.
  - Under F3's rule, that means the test case is wrong, so re-read the issue for quoted values.
  - Here that is `"None"` in quotes, which points to string annotations and `from __future__ import annotations`.
  - The agent had 13 calls left at call 16, with the right function already on screen.
- **F0 (already in D2):** saves 2 calls.
- **F2, `find.py`:** saves the 5 no-match greps and the double search.
  - `find.py get_type_hints __annotations__ return_annotation` would have answered in one call, with "no match" for the first two.
  - The hit for `return_annotation` points straight at `get_typed_return_annotation`.

**Why it would likely flip:** this was never a navigation problem past call 16. The whole loss is the wrong test case, plus about 9 calls of friction. A one-line fix needs about 4 calls once the agent sees the bug happen.
