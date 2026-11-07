# fastapi_13713: Add OpenAPI `external_docs` to `FastAPI`

[Full trace](../traces/fastapi_13713.md) · stopped by: call budget · 29 calls · first source edit: call 19 · `check.py` never ran · could it be won: **yes**

## In short

The fix needs five small, mechanical edits:
- a parameter on `FastAPI.__init__`;
- an attribute;
- passing it into `get_openapi(...)`;
- a parameter on `get_openapi`;
- writing it to the schema.

The agent spent 14 calls finding *where* to put them in a 4,500-line file. Its first edit broke the package's import, and it never ran `check.py`. It ran out of calls before the edit that passes the value into `get_openapi(...)`.

## What the hidden tests wanted

`tests/test_application.py::test_openapi_schema` expects a **top-level** `externalDocs` key in the OpenAPI schema. The shakedown run's grader output showed this. In this run, the tests couldn't even be collected:

```
fastapi/openapi/models.py:87: in Info
    externalDocs: Optional[ExternalDocumentation] = None
E   NameError: name 'ExternalDocumentation' is not defined
```

## Where it went wrong

| Calls | What happened | Cost |
| :--- | :--- | :--- |
| 2-3 | Good start: found `FastAPI` and saw that `get_openapi` builds the schema | |
| (after 3) → 4 | Wrote `python3 .git/g4t/outline.py …` as a tool call it couldn't close, so the agent restarted and the installer ran again | 1 call |
| 5-12 | Read `applications.py` in 100-line slices (1-150, 151-250, 251-350, 530-600, 580-650) and grepped `self.title =` and `terms_of_service:`, trying to find where the metadata parameters live | 8 calls |
| 13-18 | Read `openapi/utils.py` and `openapi/models.py`. At **call 18** it noted that `ExternalDocumentation` is defined *after* `Info` (line 119 against 80), then went ahead anyway | |
| **19** | **First edit:** `externalDocs: Optional[ExternalDocumentation] = None` inside `class Info`. A class body runs at import time, so the name doesn't exist yet: **the package no longer imports.** It is also the wrong place, since the schema wants `externalDocs` at the top level, and the `OpenAPI` model already has that field | the task |
| 20-21 | Added the `get_openapi` parameter and wrote `info["externalDocs"] = …`, again inside `info` | |
| 22-27 | Navigated `applications.py` all over again: read 250-320 ("I read the wrong part"), grep `def __init__`, read 64-150, read 150-250, grep `self.title =`, read 810-840 | 6 calls |
| 28-29 | Added the `__init__` parameter and `self.external_docs = external_docs` | |
| refused | `grep -n "get_openapi(" …`: the call that would have found the last edit. Then `finish.py`. Both refused, because the budget was spent | |

The prompt says "your next call after the first edit is check.py". At call 19, 10 calls remained, and none of them was a check. A check right after the first edit would have printed `CHECK FAIL` with the `NameError`.

## How to fix it within the constraints

- **F0, command format (already in D2):** removes the restart. Saves 1 call.
- **F2, `find.py`:** this task is "add an option like the existing ones". Searching for an existing sibling option lists every line that needs a twin, in one call. That would replace calls 5-12 and 22-27, about 14 calls:
  - `python3 .git/g4t/find.py license_info external_docs externalDocs` would show the `__init__` parameter, `self.license_info =`, `license_info=self.license_info` inside `openapi()`, the `get_openapi` parameter and `info["license"]`.
  - The camelCase variant `externalDocs` would also show that `class OpenAPI` already has the field. That points the edit at the top level, not `Info`.
- **F1, `edit.py` with a built-in check:** the edit at call 19 would have come back as `EDIT APPLIED, CHECK FAIL` with this `NameError`, in the same call, because the import step fails on it.
- **Prompt line for F2** (about 90 characters): "To add an option like an existing one, find.py the existing one and mirror every hit."

**Why it would likely flip:** the shakedown version of this task got 3 of the 4 wiring edits right with the same model. Here the edits were never the hard part; navigation and a missed check were. With about 15 calls saved and the breakage caught in the same call, the five edits fit the budget comfortably.
