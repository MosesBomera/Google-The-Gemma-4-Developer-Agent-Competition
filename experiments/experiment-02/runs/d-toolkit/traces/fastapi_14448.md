# Arm D, 30 tasks: fastapi_14448

| | |
| :--- | :--- |
| Repository | fastapi/fastapi |
| Resolved | **no** |
| Stop reason | time |
| Counted tool calls | 16 |
| First source edit (call #) | 13 |
| Malformed calls | 3 |
| Compactions | 0 |
| Agent seconds | 420.0 |
| Hidden-test exit code | 1 |

## Task prompt

<details><summary>Show the full prompt</summary>

````text
You are evaluating a software engineering task for repository fastapi/fastapi.

Problem Statement:
🐛 Fix support for functools wraps and partial combined, for async and regular functions and classes in path operations and dependencies

🐛 Fix support for functools wraps and partial combined, for async and regular functions and classes in path operations and dependencies

This also uses and extends the tests created by @YuriiMotov :raised_hands: 

Should fix / related to: https://github.com/fastapi/fastapi/issues/14444

The new tests simulate the multiple combinations of how decorators could affect dependencies and path operation functions (endpoints).

The logic to analyze if a function is an async, generator, async generator,  callable instance, etc. now also checks and unwraps and extracts partials in all those levels.

The main case is when the callable is an _async_ something (function, generator, etc) because then it needs to be awaited.

But the original function could be async or not, the wrapper could be async or not. if either is async, then it has to be awaited, no matter if the other is not async. So, analyzing only the last point in the chain is not enough, it's necessary to analyze the function but also the wrapper.

This PR implements and tests all that, all those combinations.

## Task Budget (Session terminates when any budget is exhausted)
- Time allowance: 7.0 minutes
- Tool calls allowance: 29 calls
- Max loop iterations: 80 turns

## Execution Environment Rules
- Single command timeout: 240 seconds (commands exceeding this fail without ending the session)
- Command output limit: 5000 characters
- File view limit: 150 lines per read_file call
- File character limit: 10000 characters per read_file call
- Environment is offline (no network/PyPI access). All repository and test dependencies are ALREADY pre-installed. Do NOT attempt to run pip install or download packages.

## Instructions:
0. All source code is under `/workspace`. Do NOT search outside `/workspace` (e.g. `/usr/`, `/wheels/`, system site-packages). If imports fail, the issue is in the source code under `/workspace`, not in missing system packages.
1. Analyze the problem statement and any provided hints carefully to identify all requested script paths, CLI subcommands, or Python modules.
2. Inspect existing codebase conventions and test files before making edits.
3. Verify your implementation using targeted tests or inline assertions before submitting.
4. Call submit_patch only after your implementation is complete and verified.
5. As your final action, you must return a text-only response reporting your completion to terminate the session.
## Workspace Layout
The repository is located at `/workspace`. Here is the directory tree (up to 3 levels):
```
./CITATION.cff
./conftest.py
./CONTRIBUTING.md
./docs
./docs_src
./fastapi
./fastapi/applications.py
./fastapi/background.py
./fastapi/cli.py
./fastapi/_compat
./fastapi/_compat/__init__.py
./fastapi/_compat/main.py
./fastapi/_compat/may_v1.py
./fastapi/_compat/model_field.py
./fastapi/_compat/shared.py
./fastapi/_compat/v1.py
./fastapi/_compat/v2.py
./fastapi/concurrency.py
./fastapi/datastructures.py
./fastapi/dependencies
./fastapi/dependencies/__init__.py
./fastapi/dependencies/models.py
./fastapi/dependencies/utils.py
./fastapi/encoders.py
./fastapi/exception_handlers.py
./fastapi/exceptions.py
./fastapi/__init__.py
./fastapi/logger.py
./fastapi/__main__.py
./fastapi/middleware
./fastapi/middleware/asyncexitstack.py
./fastapi/middleware/cors.py
./fastapi/middleware/gzip.py
./fastapi/middleware/httpsredirect.py
./fastapi/middleware/__init__.py
./fastapi/middleware/trustedhost.py
./fastapi/middleware/wsgi.py
./fastapi/openapi
./fastapi/openapi/constants.py
./fastapi/openapi/docs.py
./fastapi/openapi/__init__.py
./fastapi/openapi/models.py
./fastapi/openapi/utils.py
./fastapi/param_functions.py
./fastapi/params.py
./fastapi/py.typed
./fastapi/requests.py
./fastapi/responses.py
./fastapi/routing.py
./fastapi/security
./fastapi/security/api_key.py
./fastapi/security/base.py
./fastapi/security/http.py
./fastapi/security/__init__.py
./fastapi/security/oauth2.py
./fastapi/security/open_id_connect_url.py
./fastapi/security/utils.py
./fastapi/staticfiles.py
./fastapi/templating.py
./fastapi/temp_pydantic_v1_params.py
./fastapi/testclient.py
./fastapi/types.py
./fastapi/utils.py
./fastapi/websockets.py
./LICENSE
./pdm_build.py
./pyproject.toml
./pytest.ini
./README.md
./requirements-docs-tests.txt
./requirements-docs.txt
./requirements-github-actions.txt
./requirements-tests.txt
./requirements-translations.txt
./requirements.txt
./scripts
./scripts/contributors.py
./scripts/coverage.sh
./scripts/deploy_docs_status.py
./scripts/docs.py
./scripts/format.sh
./scripts/label_approved.py
./scripts/lint.sh
./scripts/mkdocs_hooks.py
./scripts/notify_translations.py
./scripts/people.py
./scripts/playwright
./scripts/playwright/cookie_param_models
./scripts/playwright/header_param_models
./scripts/playwright/query_param_models
./scripts/playwright/request_form_models
./scripts/playwright/separate_openapi_schemas
./scripts/playwright/sql_databases
./scripts/sponsors.py
./scripts/test-cov-html.sh
./scripts/test.sh
./scripts/topic_repos.py
./scripts/translate.py
./SECURITY.md
./tests
```
````

</details>

## Steps

### 1. `run_skill_script` · call 1 · toolkit_installer

_+1.8 s · 2,403 in / 31 out_

**Call**

`file_path`: `"scripts/install.py"`

`skill_name`: `"toolkit"`

**Result**

**success** · `skill_name`: "toolkit" · `file_path`: "scripts/install.py"

stdout:

```text
TOOLKIT READY in /tmp/swegemma_sandbox_02d52a80-8a0_v91ietnv/workspace/.git/g4t: check.py, outline.py, finish.py
```

### 2. Final reply · toolkit_installer

_+2.2 s · 2,532 in / 6 out_

> done

### 3. `run_command` · call 2 · swe_toolkit_coder

_+10.1 s · 3,371 in / 255 out_

**Thought**

> The issue is about fixing support for `functools.wraps` and `functools.partial` combined for async and regular functions and classes in path operations and dependencies.
> The core problem seems to be that FastAPI's logic for determining if a callable is async (and thus needs to be awaited) doesn't correctly handle cases where `functools.wraps` or `functools.partial` are used, especially when combined.
> If either the original function or the wrapper is async, it should be treated as async.
>
> I need to find where FastAPI analyzes if a function is async, generator, etc.
> Looking at the file list, `fastapi/dependencies/utils.py` and `fastapi/utils.py` seem like good places to start. `fastapi/routing.py` might also be relevant as it handles path operations.
>
> Let's search for keywords like "async", "partial", "wraps", "is_async_func" (guessing the name).

**Call**

```bash
grep -rnE "partial|wraps|is_async" fastapi | grep -v "test" | head -n 20
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
fastapi/dependencies/models.py:4:from functools import cached_property, partial
fastapi/dependencies/models.py:83:        if isinstance(unwrapped, partial):
fastapi/dependencies/models.py:95:    def is_async_gen_callable(self) -> bool:
fastapi/dependencies/models.py:114:        if self.is_gen_callable or self.is_async_gen_callable:
fastapi/dependencies/utils.py:270:                (dependant.is_gen_callable or dependant.is_async_gen_callable)
fastapi/dependencies/utils.py:553:    elif dependant.is_async_gen_callable:
fastapi/dependencies/utils.py:636:            use_sub_dependant.is_gen_callable or use_sub_dependant.is_async_gen_callable
fastapi/routing.py:65:from starlette._utils import is_async_callable
fastapi/routing.py:92:        func if is_async_callable(func) else functools.partial(run_in_threadpool, func)  # type:ignore
```

### 4. `read_file` · call 3 · swe_toolkit_coder

_+13.7 s · 3,938 in / 123 out_

**Thought**

> Okay, `fastapi/dependencies/models.py` seems to have some logic related to `partial` and `is_async_gen_callable`.
> `fastapi/routing.py` uses `is_async_callable` from `starlette._utils`.
>
> Let's examine `fastapi/dependencies/models.py` around line 83 and 95.

**Call**

`end_line`: `120`

`filepath`: `"fastapi/dependencies/models.py"`

`start_line`: `70`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `start_line`: 70 · `end_line`: 116 · `total_lines`: 116 · `is_truncated`: false

content:

```python
            return True
        if self.security_scopes_param_name is not None:
            return True
        for sub_dep in self.dependencies:
            if sub_dep._uses_scopes:
                return True
        return False

    @cached_property
    def _unwrapped_call(self) -> Any:
        if self.call is None:
            return self.call  # pragma: no cover
        unwrapped = inspect.unwrap(self.call)
        if isinstance(unwrapped, partial):
            unwrapped = unwrapped.func
        return unwrapped

    @cached_property
    def is_gen_callable(self) -> bool:
        if inspect.isgeneratorfunction(self._unwrapped_call):
            return True
        dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
        return inspect.isgeneratorfunction(dunder_call)

    @cached_property
    def is_async_gen_callable(self) -> bool:
        if inspect.isasyncgenfunction(self._unwrapped_call):
            return True
        dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
        return inspect.isasyncgenfunction(dunder_call)

    @cached_property
    def is_coroutine_callable(self) -> bool:
        if inspect.isroutine(self._unwrapped_call):
            return iscoroutinefunction(self._unwrapped_call)
        if inspect.isclass(self._unwrapped_call):
            return False
        dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
        return iscoroutinefunction(dunder_call)

    @cached_property
    def computed_scope(self) -> Union[str, None]:
        if self.scope:
            return self.scope
        if self.is_gen_callable or self.is_async_gen_callable:
            return "request"
        return None
```

### 5. `run_command` · call 4 · swe_toolkit_coder

_+70.8 s · 4,649 in / 2,081 out_

**Thought**

> In `fastapi/dependencies/models.py`, `_unwrapped_call` does:
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         unwrapped = inspect.unwrap(self.call)
>         if isinstance(unwrapped, partial):
>             unwrapped = unwrapped.func
>         return unwrapped
> ```
> This only unwraps once. If there are multiple layers of `partial` or `wraps`, it might not be enough. Also, `inspect.unwrap` handles `__wrapped__` (from `functools.wraps`), but it doesn't handle `partial` recursively.
>
> Wait, `inspect.unwrap` follows the `__wrapped__` chain. But `partial` objects don't have `__wrapped__`, they have `func`.
>
> The problem statement says: "The logic to analyze if a function is an async, generator, async generator, callable instance, etc. now also checks and unwraps and extracts partials in all those levels." and "if either is async, then it has to be awaited, no matter if the other is not async."
>
> Wait, if I have a `partial` of an async function, the `partial` object itself is not async, but calling it returns a coroutine.
> If I have a `wraps` of an async function, the wrapper is async.
>
> Let's see how `iscoroutinefunction` works. It checks if the function is a coroutine function.
>
> If I have:
> ```python
> async def my_async_func():
>     pass
>
> p = partial(my_async_func)
> ```
> `inspect.iscoroutinefunction(p)` is `False`.
> `inspect.iscoroutinefunction(p.func)` is `True`.
>
> If I have:
> ```python
> def my_func():
>     pass
>
> p = partial(my_func)
> ```
> `inspect.iscoroutinefunction(p)` is `False`.
> `inspect.iscoroutinefunction(p.func)` is `False`.
>
> Now consider `functools.wraps`.
> ```python
> async def my_async_func():
>     pass
>
> def wrapper(*args, **kwargs):
>     return my_async_func(*args, **kwargs)
>
> wrapper = wraps(my_async_func, wrapper)
> ```
> `inspect.iscoroutinefunction(wrapper)` is `False` because `wrapper` is a regular function. But it returns a coroutine.
>
> Wait, the problem says: "if either is async, then it has to be awaited, no matter if the other is not async."
>
> If the wrapper is async, it must be awaited.
> If the wrapped function is async, and the wrapper just calls it and returns the result, the result will be a coroutine, so the wrapper's call must be awaited.
>
> Actually, if a function returns a coroutine, it's effectively async.
>
> Let's look at `is_coroutine_callable` in `fastapi/dependencies/models.py`:
> ```python
>     @cached_property
>     def is_coroutine_callable(self) -> bool:
>         if inspect.isroutine(self._unwrapped_call):
>             return iscoroutinefunction(self._unwrapped_call)
>         if inspect.isclass(self._unwrapped_call):
>             return False
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return iscoroutinefunction(dunder_call)
> ```
>
> If `self._unwrapped_call` is a `partial` of an async function, `iscoroutinefunction(self._unwrapped_call)` is `False`.
> But `_unwrapped_call` already handles one level of `partial`:
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         unwrapped = inspect.unwrap(self.call)
>         if isinstance(unwrapped, partial):
>             unwrapped = unwrapped.func
>         return unwrapped
> ```
> So if `self.call` is a `partial` of an async function, `_unwrapped_call` will be the async function, and `iscoroutinefunction` will return `True`.
>
> But what if it's a `partial` of a `partial` of an async function? Or a `wraps` of a `partial` of an async function?
>
> The problem says we need to unwrap and extract partials in all levels.
>
> Let's see if we can implement a recursive unwrapping.
>
> ```python
> def get_unwrapped_call(call):
>     while True:
>         call = inspect.unwrap(call)
>         if isinstance(call, partial):
>             call = call.func
>         else:
>             break
>     return call
> ```
> Wait, `inspect.unwrap` already follows `__wrapped__`.
>
> If I have `partial(partial(async_func))`:
> 1. `inspect.unwrap(partial(partial(async_func)))` -> `partial(partial(async_func))` (no `__wrapped__`)
> 2. `isinstance(..., partial)` -> `True` -> `call = partial(async_func)`
> 3. Loop again.
> 4. `inspect.unwrap(partial(async_func))` -> `partial(async_func)`
> 5. `isinstance(..., partial)` -> `True` -> `call = async_func`
> 6. Loop again.
> 7. `inspect.unwrap(async_func)` -> `async_func`
> 8. `isinstance(..., partial)` -> `False` -> break.
> 9. Return `async_func`.
>
> This seems correct for `partial`. What about `wraps`?
> `inspect.unwrap` handles `wraps`.
>
> What if we have `partial(wrapped_async_func)` where `wrapped_async_func` is a function decorated with `@wraps(async_func)`?
> 1. `inspect.unwrap(partial(wrapped_async_func))` -> `partial(wrapped_async_func)`
> 2. `isinstance(..., partial)` -> `True` -> `call = wrapped_async_func`
> 3. Loop again.
> 4. `inspect.unwrap(wrapped_async_func)` -> `async_func`
> 5. `isinstance(..., partial)` -> `False` -> break.
> 6. Return `async_func`.
>
> This also seems correct.
>
> Now, what about the "if either is async" part?
> "But the original function could be async or not, the wrapper could be async or not. if either is async, then it has to be awaited, no matter if the other is not async. So, analyzing only the last point in the chain is not enough, it's necessary to analyze the function but also the wrapper."
>
> This is interesting. If I have a regular function that wraps an async function, the regular function is NOT a coroutine function, but it returns a coroutine.
>
> Example:
> ```python
> async def async_func():
>     return 1
>
> def wrapper():
>     return async_func()
>
> # wrapper() returns a coroutine.
> ```
> In this case, `inspect.iscoroutinefunction(wrapper)` is `False`.
> But `wrapper()` needs to be awaited.
>
> Wait, if `wrapper` is not async, but it returns a coroutine, then `await wrapper()` will work.
> But FastAPI uses `iscoroutinefunction` to decide whether to `await` the call.
>
> If `iscoroutinefunction(func)` is `False`, FastAPI might call it synchronously.
> If `func()` returns a coroutine, and FastAPI doesn't `await` it, the coroutine is never executed and a warning "RuntimeWarning: coroutine '...' was never awaited" is issued.
>
> So we need to detect if ANY function in the wrap/partial chain is async.
>
> Let's see how we can do that. We can iterate through the chain and check if any of them are async.
>
> ```python
> def is_async_callable(call):
>     while True:
>         if iscoroutinefunction(call) or isasyncgenfunction(call):
>             return True
>         call = inspect.unwrap(call)
>         if isinstance(call, partial):
>             call = call.func
>         else:
>             # If it's not a partial and inspect.unwrap didn't change it, we are done
>             # But wait, inspect.unwrap might have changed it.
>             # We need to check if we've reached a fixed point.
>             break
> ```
> Wait, `inspect.unwrap` returns the original function.
>
> Let's refine the "any in chain" logic.
>
> ```python
> def is_async_callable(call):
>     current = call
>     while True:
>         if iscoroutinefunction(current) or isasyncgenfunction(current):
>             return True
>         
>         # Try unwrapping
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         #

**Call**

```bash
grep -rn "iscoroutinefunction" fastapi | grep -v "test"
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
fastapi/dependencies/models.py:13:    from inspect import iscoroutinefunction
fastapi/dependencies/models.py:15:    from asyncio import iscoroutinefunction
fastapi/dependencies/models.py:104:            return iscoroutinefunction(self._unwrapped_call)
fastapi/dependencies/models.py:108:        return iscoroutinefunction(dunder_call)
fastapi/routing.py:132:    # assert asyncio.iscoroutinefunction(func), "WebSocket endpoints must be async"
```

### 6. `read_file` · call 5 · swe_toolkit_coder

_+120.1 s · 6,895 in / 1,763 out_

**Thought**

> Wait, `fastapi/dependencies/models.py` imports `iscoroutinefunction` from both `inspect` and `asyncio`.
> Actually, `inspect.iscoroutinefunction` is generally preferred.
>
> Let's look at `fastapi/dependencies/models.py` again.
>
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         unwrapped = inspect.unwrap(self.call)
>         if isinstance(unwrapped, partial):
>             unwrapped = unwrapped.func
>         return unwrapped
> ```
>
> And:
> ```python
>     @cached_property
>     def is_coroutine_callable(self) -> bool:
>         if inspect.isroutine(self._unwrapped_call):
>             return iscoroutinefunction(self._unwrapped_call)
>         if inspect.isclass(self._unwrapped_call):
>             return False
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return iscoroutinefunction(dunder_call)
> ```
>
> If we want to check if ANY in the chain is async, we should change how we determine `is_coroutine_callable`, `is_gen_callable`, and `is_async_gen_callable`.
>
> Wait, if a function is a generator, it's not a coroutine function.
> If it's an async generator, it's an async generator function.
>
> Let's see what `is_gen_callable` does:
> ```python
>     @cached_property
>     def is_gen_callable(self) -> bool:
>         if inspect.isgeneratorfunction(self._unwrapped_call):
>             return True
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return inspect.isgeneratorfunction(dunder_call)
> ```
>
> And `is_async_gen_callable`:
> ```python
>     @cached_property
>     def is_async_gen_callable(self) -> bool:
>         if inspect.isasyncgenfunction(self._unwrapped_call):
>             return True
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return inspect.isasyncgenfunction(dunder_call)
> ```
>
> The problem is that `_unwrapped_call` only unwraps once.
>
> Let's implement a helper to recursively unwrap and check for a property.
>
> ```python
> def check_async_chain(call, check_func):
>     current = call
>     while True:
>         if check_func(current):
>             return True
>         
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Wait, if `current` is a class, `inspect.unwrap(current)` might be the class itself.
> If `current` is a class, we should also check its `__call__` method.
>
> Let's see how `is_coroutine_callable` handles classes:
> ```python
>     @cached_property
>     def is_coroutine_callable(self) -> bool:
>         if inspect.isroutine(self._unwrapped_call):
>             return iscoroutinefunction(self._unwrapped_call)
>         if inspect.isclass(self._unwrapped_call):
>             return False
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return iscoroutinefunction(dunder_call)
> ```
> Wait, if it's a class, it returns `False`. But a class can be callable if it has a `__call__` method.
> The code does:
> ```python
>         if inspect.isclass(self._unwrapped_call):
>             return False
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return iscoroutinefunction(dunder_call)
> ```
> So if it's a class, it returns `False` immediately. This seems to contradict the "classes in path operations and dependencies" part of the problem statement.
>
> Wait, if I have:
> ```python
> class MyDep:
>     async def __call__(self):
>         return 1
>
> dep = MyDep()
> ```
> `dep` is an instance of `MyDep`. `inspect.isclass(dep)` is `False`.
> `dunder_call = getattr(dep, "__call__", None)` will be the `__call__` method.
> `iscoroutinefunction(dunder_call)` will be `True`.
> So it works for instances of classes.
>
> But what if I pass the class itself?
> ```python
> def my_dep():
>     return 1
>
> # FastAPI allows using the class as a dependency if it's callable? 
> # Usually you pass an instance or a function.
> ```
> Actually, if you pass a class, FastAPI might try to instantiate it.
>
> Let's look at the problem statement again: "Fix support for functools wraps and partial combined, for async and regular functions and classes in path operations and dependencies".
>
> If I have a class that is wrapped or partialled.
>
> Example:
> ```python
> class MyDep:
>     async def __call__(self):
>         return 1
>
> dep = MyDep()
> p = partial(dep)
> ```
> `_unwrapped_call` will be `dep`.
> `is_coroutine_callable` will check `iscoroutinefunction(dep)` (False), then `inspect.isclass(dep)` (False), then `iscoroutinefunction(dep.__call__)` (True).
> So it works.
>
> But what if:
> ```python
> def wrapper(func):
>     @wraps(func)
>     def wrapped(*args, **kwargs):
>         return func(*args, **kwargs)
>     return wrapped
>
> dep = MyDep()
> p = partial(wrapper(dep))
> ```
> 1. `_unwrapped_call` will be `wrapper(dep)`.
> 2. `is_coroutine_callable`:
>    - `inspect.isroutine(wrapper(dep))` is `True`.
>    - `iscoroutinefunction(wrapper(dep))` is `False` (it's a regular function).
>    - Returns `False`.
>
> But `wrapper(dep)` returns a coroutine because `dep()` returns a coroutine.
> So it should be `True`.
>
> This is exactly what the problem statement says: "if either is async, then it has to be awaited, no matter if the other is not async."
>
> So we need to check the whole chain.
>
> Let's implement a helper function to check if any function in the chain is async.
>
> I should put this helper in `fastapi/dependencies/models.py` or a utility file. Since it's used in `Dependant` class, maybe in `models.py` or `utils.py`.
>
> Wait, `fastapi/dependencies/models.py` is where `Dependant` is defined.
>
> Let's see where `iscoroutinefunction` is imported from.
> ```python
>     from inspect import iscoroutinefunction
>     from asyncio import iscoroutinefunction
> ```
> Wait, it's imported from both? That's weird.
> Let's check the imports in `fastapi/dependencies/models.py`.

**Call**

`end_line`: `20`

`filepath`: `"fastapi/dependencies/models.py"`

`start_line`: `1`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `start_line`: 1 · `end_line`: 20 · `total_lines`: 116 · `is_truncated`: false

content:

```python
import inspect
import sys
from dataclasses import dataclass, field
from functools import cached_property, partial
from typing import Any, Callable, List, Optional, Sequence, Union

from fastapi._compat import ModelField
from fastapi.security.base import SecurityBase
from fastapi.types import DependencyCacheKey
from typing_extensions import Literal

if sys.version_info >= (3, 13):  # pragma: no cover
    from inspect import iscoroutinefunction
else:  # pragma: no cover
    from asyncio import iscoroutinefunction


@dataclass
class SecurityRequirement:
    security_scheme: SecurityBase
```

### 7. `run_command` · call 6 · swe_toolkit_coder

_+164.8 s · 8,890 in / 1,574 out_

**Thought**

> Ah, it's a compatibility thing for Python 3.13.
>
> Now let's implement the recursive check.
>
> I'll create a helper function `_is_async_callable(call)` that checks if any part of the chain is async.
>
> ```python
> def _is_async_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if iscoroutinefunction(current):
>             return True
>         
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Wait, what about `is_async_gen_callable` and `is_gen_callable`?
> They should also check the chain.
>
> ```python
> def _is_async_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isasyncgenfunction(current):
>             return True
>         
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
>
> def _is_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isgeneratorfunction(current):
>             return True
>         
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> And then update `Dependant` properties.
>
> Wait, `is_coroutine_callable` also checks `__call__`.
>
> ```python
>     @cached_property
>     def is_coroutine_callable(self) -> bool:
>         if inspect.isroutine(self._unwrapped_call):
>             return iscoroutinefunction(self._unwrapped_call)
>         if inspect.isclass(self._unwrapped_call):
>             return False
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return iscoroutinefunction(dunder_call)
> ```
>
> If we use the recursive check, we should also check `__call__` at each step?
> No, if it's an instance of a class, `inspect.unwrap` won't do anything, and it's not a `partial`.
> So we should check `__call__` if it's not a routine.
>
> Let's refine the helper:
>
> ```python
> def _is_async_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if iscoroutinefunction(current):
>             return True
>         
>         # Check __call__ if it's not a routine (e.g. it's an instance)
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and iscoroutinefunction(dunder_call):
>                 return True
>
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Wait, if `current` is a class, `inspect.isroutine(current)` is `False` and `inspect.isclass(current)` is `True`.
> So it won't check `__call__` of the class. This matches the original behavior.
>
> Let's see if we can unify this.
>
> ```python
> def _check_callable_chain(call: Any, check_func: Callable[[Any], bool]) -> bool:
>     current = call
>     while True:
>         if check_func(current):
>             return True
>         
>         # Check __call__ if it's not a routine and not a class
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and check_func(dunder_call):
>                 return True
>
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Then:
> ```python
>     @cached_property
>     def is_gen_callable(self) -> bool:
>         return _check_callable_chain(self.call, inspect.isgeneratorfunction)
>
>     @cached_property
>     def is_async_gen_callable(self) -> bool:
>         return _check_callable_chain(self.call, inspect.isasyncgenfunction)
>
>     @cached_property
>     def is_coroutine_callable(self) -> bool:
>         return _check_callable_chain(self.call, iscoroutinefunction)
> ```
>
> Wait, `self.call` might be `None`.
> The original `_unwrapped_call` handled `None`.
>
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         unwrapped = inspect.unwrap(self.call)
>         if isinstance(unwrapped, partial):
>             unwrapped = unwrapped.func
>         return unwrapped
> ```
>
> If `self.call` is `None`, `_check_callable_chain(None, ...)` will:
> 1. `check_func(None)` -> `False`
> 2. `inspect.isroutine(None)` -> `False`, `inspect.isclass(None)` -> `False`.
> 3. `getattr(None, "__call__", None)` -> `None`.
> 4. `inspect.unwrap(None)` -> `None`.
> 5. `isinstance(None, partial)` -> `False`.
> 6. Break.
> 7. Return `False`.
>
> This seems correct.
>
> Wait, I should check if `_unwrapped_call` is still needed.
> It's used in `is_gen_callable`, `is_async_gen_callable`, `is_coroutine_callable` and `computed_scope`.
>
> If I replace the logic in those properties, `_unwrapped_call` might become unused.
> Let's check where else it's used.

**Call**

```bash
grep -n "_unwrapped_call" fastapi/dependencies/models.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
79:    def _unwrapped_call(self) -> Any:
89:        if inspect.isgeneratorfunction(self._unwrapped_call):
91:        dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
96:        if inspect.isasyncgenfunction(self._unwrapped_call):
98:        dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
103:        if inspect.isroutine(self._unwrapped_call):
104:            return iscoroutinefunction(self._unwrapped_call)
105:        if inspect.isclass(self._unwrapped_call):
107:        dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
```

### 8. `read_file` · call 7 · swe_toolkit_coder

_+174.5 s · 10,718 in / 332 out_

**Thought**

> It's only used in those three properties.
>
> Wait, I should also check if `is_async_callable` from `starlette._utils` is used in `fastapi/routing.py` and if it needs similar fixing.
> The problem statement says "in path operations and dependencies".
> `fastapi/routing.py` handles path operations.
>
> ```python
> fastapi/routing.py:65:from starlette._utils import is_async_callable
> fastapi/routing.py:92:        func if is_async_callable(func) else functools.partial(run_in_threadpool, func)  # type:ignore
> ```
>
> If `func` is a `partial` of an async function, `is_async_callable(func)` might be `False`.
> Let's check `starlette._utils.is_async_callable`. Since I don't have starlette source code easily accessible (it's a dependency), I should check if I can find it in the environment or if I should implement a similar check in FastAPI.
>
> Wait, if `is_async_callable` is from starlette, I can't change it. But maybe FastAPI should unwrap it before passing it to `is_async_callable`?
>
> Let's see `fastapi/routing.py` around line 92.

**Call**

`end_line`: `100`

`filepath`: `"fastapi/routing.py"`

`start_line`: `80`

**Result**

**ok** · `filepath`: "fastapi/routing.py" · `start_line`: 80 · `end_line`: 100 · `total_lines`: 4517 · `is_truncated`: false

content:

```python


# Copy of starlette.routing.request_response modified to include the
# dependencies' AsyncExitStack
def request_response(
    func: Callable[[Request], Union[Awaitable[Response], Response]],
) -> ASGIApp:
    """
    Takes a function or coroutine `func(request) -> response`,
    and returns an ASGI application.
    """
    f: Callable[[Request], Awaitable[Response]] = (
        func if is_async_callable(func) else functools.partial(run_in_threadpool, func)  # type:ignore
    )

    async def app(scope: Scope, receive: Receive, send: Send) -> None:
        request = Request(scope, receive, send)

        async def app(scope: Scope, receive: Receive, send: Send) -> None:
            # Starts customization
            response_awaited = False
```

### 9. `run_command` · call 8 · swe_toolkit_coder

_+188.3 s · 11,335 in / 470 out_

**Thought**

> Wait, `request_response` is a helper.
>
> If `func` is a `partial` of an async function, `is_async_callable(func)` might be `False`.
> If so, it will be wrapped in `run_in_threadpool(func)`.
> `run_in_threadpool` is for synchronous functions. If `func` is actually async, `run_in_threadpool` will call it and get a coroutine, but it won't await it.
>
> So we should probably unwrap `func` before calling `is_async_callable`.
>
> But wait, if we unwrap `func`, we get the original async function. But we still need to call the `partial` (with its arguments).
>
> If `func` is `partial(async_func, a=1)`, then `is_async_callable(func)` is `False`.
> If we change it to `is_async_callable(inspect.unwrap(func))`, it's still `False` because `partial` doesn't have `__wrapped__`.
> If we use our recursive unwrap, we get `async_func`, and `is_async_callable(async_func)` is `True`.
> Then `f` becomes `func` (the `partial`).
> When `f(request)` is called, it's `partial(async_func, a=1)(request)`, which returns a coroutine.
> And `request_response`'s `app` will `await` it.
>
> So we need a way to check if a callable is "effectively" async.
>
> Let's see if we can implement `is_async_callable` in `fastapi/utils.py` or similar, and use it in both `dependencies/models.py` and `routing.py`.
>
> Actually, `fastapi/utils.py` seems like a good place for such a utility.
>
> Let's check `fastapi/utils.py` to see if there's already something similar.

**Call**

```bash
grep -n "async" fastapi/utils.py | head -n 20
```

**Result**

**ok** · `exit_code`: 0

### 10. `read_file` · call 9 · swe_toolkit_coder

_+209.7 s · 11,839 in / 750 out_

**Thought**

> Nothing in `fastapi/utils.py`.
>
> Let's implement `is_async_callable` in `fastapi/utils.py`.
>
> ```python
> import inspect
> from functools import partial
> from typing import Any, Callable
>
> # We need iscoroutinefunction. 
> # In fastapi/dependencies/models.py it was handled for Python 3.13.
> # Let's do the same.
>
> import sys
> if sys.version_info >= (3, 13):
>     from inspect import iscoroutinefunction
> else:
>     from asyncio import iscoroutinefunction
>
> def is_async_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if iscoroutinefunction(current):
>             return True
>         
>         # Check __call__ if it's not a routine and not a class
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and iscoroutinefunction(dunder_call):
>                 return True
>
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Wait, I should also handle `isasyncgenfunction`.
>
> ```python
> def is_async_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isasyncgenfunction(current):
>             return True
>         
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and inspect.isasyncgenfunction(dunder_call):
>                 return True
>
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
>
> def is_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isgeneratorfunction(current):
>             return True
>         
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and inspect.isgeneratorfunction(dunder_call):
>                 return True
>
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>             
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Wait, if I put these in `fastapi/utils.py`, I can use them in `fastapi/dependencies/models.py` and `fastapi/routing.py`.
>
> Let's check if `fastapi/utils.py` already has imports I can use.

**Call**

`end_line`: `50`

`filepath`: `"fastapi/utils.py"`

`start_line`: `1`

**Result**

**ok** · `filepath`: "fastapi/utils.py" · `start_line`: 1 · `end_line`: 50 · `total_lines`: 260 · `is_truncated`: false

content:

```python
import re
import warnings
from dataclasses import is_dataclass
from typing import (
    TYPE_CHECKING,
    Any,
    Dict,
    MutableMapping,
    Optional,
    Set,
    Type,
    Union,
    cast,
)
from weakref import WeakKeyDictionary

import fastapi
from fastapi._compat import (
    PYDANTIC_V2,
    BaseConfig,
    ModelField,
    PydanticSchemaGenerationError,
    Undefined,
    UndefinedType,
    Validator,
    annotation_is_pydantic_v1,
    lenient_issubclass,
    may_v1,
)
from fastapi.datastructures import DefaultPlaceholder, DefaultType
from pydantic import BaseModel
from pydantic.fields import FieldInfo
from typing_extensions import Literal

if TYPE_CHECKING:  # pragma: nocover
    from .routing import APIRoute

# Cache for `create_cloned_field`
_CLONED_TYPES_CACHE: MutableMapping[Type[BaseModel], Type[BaseModel]] = (
    WeakKeyDictionary()
)


def is_body_allowed_for_status_code(status_code: Union[int, str, None]) -> bool:
    if status_code is None:
        return True
    # Ref: https://github.com/OAI/OpenAPI-Specification/blob/main/versions/3.1.0.md#patterned-fields-1
    if status_code in {
        "default",
        "1XX",
```

### 11. Text reply · swe_toolkit_coder

_+264.9 s · 13,037 in / 1,895 out_

> I'll add the helpers to `fastapi/utils.py`.
>
> Wait, I need to be careful about imports. `inspect` and `sys` are not imported in `fastapi/utils.py`.
>
> Let's refine the implementation.
>
> ```python
> import inspect
> import sys
> from functools import partial
> # ... other imports
>
> if sys.version_info >= (3, 13):
>     from inspect import iscoroutinefunction
> else:
>     from asyncio import iscoroutinefunction
>
> def is_async_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if iscoroutinefunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and iscoroutinefunction(dunder_call):
>                 return True
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         if isinstance(current, partial):
>             current = current.func
>             continue
>         break
>     return False
>
> def is_async_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isasyncgenfunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and inspect.isasyncgenfunction(dunder_call):
>                 return True
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         if isinstance(current, partial):
>             current = current.func
>             continue
>         break
>     return False
>
> def is_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isgeneratorfunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and inspect.isgeneratorfunction(dunder_call):
>                 return True
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         if isinstance(current, partial):
>             current = current.func
>             continue
>         break
>     return False
> ```
>
> Now let's see how to integrate this into `fastapi/dependencies/models.py`.
>
> I will:
> 1. Add these functions to `fastapi/utils.py`.
> 2. Import them in `fastapi/dependencies/models.py`.
> 3. Update `Dependant` properties.
> 4. Update `fastapi/routing.py` to use `fastapi.utils.is_async_callable` instead of `starlette._utils.is_async_callable`.
>
> Wait, if I change `fastapi/routing.py` to use `fastapi.utils.is_async_callable`, I should make sure it's compatible.
>
> Let's start by adding the functions to `fastapi/utils.py`.
>
> Wait, I should check if `iscoroutinefunction` is already available in `fastapi/utils.py` or if I should import it. It's not.
>
> Let's use a heredoc to add the imports and functions to `fastapi/utils.py`.
>
> Wait, I should put the imports at the top.

### 12. Final reply · swe_toolkit_coder

_+264.9 s_

> <|tool_call>call:run_command{command:<|"|>python3 -c "
> import sys
> with open('fastapi/utils.py', 'r') as f:
>     lines = f.readlines()
>
> # Add imports
> new_imports = [
>     'import inspect\n',
>     'import sys\n',
>     'from functools import partial\n',
> ]
>
> # Find where to insert imports. After 'from typing_extensions import Literal'
> insert_pos = -1
> for i, line in enumerate(lines):
>     if 'from typing_extensions import Literal' in line:
>         insert_pos = i + 1
>         break
>
> if insert_pos != -1:
>     lines[insert_pos:insert_pos] = new_imports
>
> # Add the iscoroutinefunction compatibility
> compat_code = [
>     '\n',
>     'if sys.version_info >= (3, 13):  # pragma: no cover\n',
>     '    from inspect import iscoroutinefunction\n',
>     'else:  # pragma: no cover\n',
>     '    from asyncio import iscoroutinefunction\n',
>     '\n',
> ]
> lines[insert_pos + len(new_imports):insert_pos + len(new_imports)] = compat_code
>
> # Add the functions at the end of the file
> functions_code = [
>     '\n',
>     'def is_async_callable(call: Any) -> bool:\n',
>     '    current = call\n',
>     '    while True:\n',
>     '        if iscoroutinefunction(current):\n',
>     '            return True\n',
>     '        if not inspect.isroutine(current) and not inspect.isclass(current):\n',
>     '            dunder_call = getattr(current, \"__call__\", None)\n',
>     '            if dunder_call and iscoroutinefunction(dunder_call):\n',
>     '                return True\n',
>     '        unwrapped = inspect.unwrap(current)\n',
>     '        if unwrapped is not current:\n',
>     '            current = unwrapped\n',
>     '            continue\n',
>     '        if isinstance(current, partial):\n',
>     '            current = current.func\n',
>     '            continue\n',
>     '        break\n',
>     '    return False\n',
>     '\n',
>     'def is_async_gen_callable(call: Any) -> bool:\n',
>     '    current = call\n',
>     '    while True:\n',
>     '        if inspect.isasyncgenfunction(current):\n',
>     '            return True\n',
>     '        if not inspect.isroutine(current) and not inspect.isclass(current):\n',
>     '            dunder_call = getattr(current, \"__call__\", None)\n',
>     '            if dunder_call and inspect.isasyncgenfunction(dunder_call):\n',
>     '                return True\n',
>     '        unwrapped = inspect.unwrap(current)\n',
>     '        if unwrapped is not current:\n',
>     '            current = unwrapped\n',
>     '            continue\n',
>     '        if isinstance(current, partial):\n',
>     '            current = current.func\n',
>     '            continue\n',
>     '        break\n',
>     '    return False\n',
>     '\n',
>     'def is_gen_callable(call: Any) -> bool:\n',
>     '    current = call\n',
>     '    while True:\n',
>     '        if inspect.isgeneratorfunction(current):\n',
>     '            return True\n',
>     '        if not inspect.isroutine(current) and not inspect.isclass(current):\n',
>     '            dunder_call = getattr(current, \"__call__\", None)\n',
>     '            if dunder_call and inspect.isgeneratorfunction(dunder_call):\n',
>     '                return True\n',
>     '        unwrapped = inspect.unwrap(current)\n',
>     '        if unwrapped is not current:\n',
>     '            current = unwrapped\n',
>     '            continue\n',
>     '        if isinstance(current, partial):\n',
>     '            current = current.func\n',
>     '            continue\n',
>     '        break\n',
>     '    return False\n',
> ]
> lines.extend(functions_code)
>
> with open('fastapi/utils.py', 'w') as f:
>     f.writelines(lines)
> "
> ]<tool_call|>

### 13. Text reply · harness

_+264.9 s_

> Your previous response reached the token limit before the tool call finished closing (<|tool_call|> was cut off). Do NOT repeat your prior reasoning in thought—emit your next tool call immediately, and if calling edit_file or write_file, split the change into smaller incremental edits.

### 14. `run_skill_script` · call 10 · toolkit_installer

_+265.8 s · 957 in / 31 out_

**Call**

`file_path`: `"scripts/install.py"`

`skill_name`: `"toolkit"`

**Result**

**success** · `skill_name`: "toolkit" · `file_path`: "scripts/install.py"

stdout:

```text
TOOLKIT READY in /tmp/swegemma_sandbox_02d52a80-8a0_v91ietnv/workspace/.git/g4t: check.py, outline.py, finish.py
```

### 15. Final reply · toolkit_installer

_+266.2 s · 1,086 in / 6 out_

> done

### 16. `run_command` · call 11 · swe_toolkit_coder

_+326.9 s · 7,278 in / 2,078 out_

**Thought**

> The user wants to fix support for `functools.wraps` and `functools.partial` combined for async and regular functions and classes in path operations and dependencies.
>
> Looking at `fastapi/dependencies/models.py`, the `_unwrapped_call` property only unwraps once and then checks for `partial`.
>
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         unwrapped = inspect.unwrap(self.call)
>         if isinstance(unwrapped, partial):
>             unwrapped = unwrapped.func
>         return unwrapped
> ```
>
> If there are multiple layers of `wraps` and `partial`, this might not be enough. For example, `partial(wrap(func))` or `wrap(partial(func))`.
>
> The problem statement says:
> "The logic to analyze if a function is an async, generator, async generator, callable instance, etc. now also checks and unwraps and extracts partials in all those levels."
> "But the original function could be async or not, the wrapper could be async or not. if either is async, then it has to be awaited, no matter if the other is not async. So, analyzing only the last point in the chain is not enough, it's necessary to analyze the function but also the wrapper."
>
> Wait, if *either* is async, it has to be awaited?
> If I have a sync wrapper around an async function, the wrapper itself is sync, but it returns a coroutine. So the wrapper is "async" in the sense that it returns something that needs to be awaited.
> Actually, if the wrapper is sync and returns a coroutine, `iscoroutinefunction(wrapper)` is False, but `wrapper()` returns a coroutine.
> However, `inspect.iscoroutinefunction` checks if the function is defined with `async def`.
>
> If I have:
> ```python
> async def my_async_func():
>     return 1
>
> def my_sync_wrapper(func):
>     @wraps(func)
>     def wrapper(*args, **kwargs):
>         return func(*args, **kwargs)
>     return wrapper
>
> wrapped = my_sync_wrapper(my_async_func)
> ```
> `wrapped` is a sync function that returns a coroutine.
>
> If I have:
> ```python
> async def my_async_wrapper(func):
>     @wraps(func)
>     async def wrapper(*args, **kwargs):
>         return await func(*args, **kwargs)
>     return wrapper
> ```
> `wrapped` is an async function.
>
> The issue says: "if either is async, then it has to be awaited".
>
> Let's look at how `fastapi` currently determines if it should await a dependency.
> In `fastapi/dependencies/utils.py`, it uses `dependant.is_async_gen_callable` and `dependant.is_coroutine_callable`.
>
> In `fastapi/dependencies/models.py`:
> ```python
>     @cached_property
>     def is_coroutine_callable(self) -> bool:
>         if inspect.isroutine(self._unwrapped_call):
>             return iscoroutinefunction(self._unwrapped_call)
>         if inspect.isclass(self._unwrapped_call):
>             return False
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return iscoroutinefunction(dunder_call)
> ```
>
> If `self._unwrapped_call` is a sync wrapper around an async function, `iscoroutinefunction(self._unwrapped_call)` is False.
>
> The proposed fix should probably involve a loop that unwraps and checks for async-ness at each level.
>
> Wait, if the wrapper is sync but returns a coroutine, is it considered "async"?
> Usually, in FastAPI, if it's not an `async def` function, it's run in a threadpool.
> If a sync function returns a coroutine, and FastAPI runs it in a threadpool, the threadpool will return the coroutine object, which is not what we want. We want to await it.
>
> So if any function in the chain is `async def`, the whole thing should be treated as async.
>
> Let's refine the `_unwrapped_call` or create a helper to check if any level is async.
>
> Actually, the problem statement says: "The logic to analyze if a function is an async, generator, async generator, callable instance, etc. now also checks and unwraps and extracts partials in all those levels."
>
> Let's see where else this is used.
> `fastapi/routing.py` uses `is_async_callable(func)`.
> `is_async_callable` is imported from `starlette._utils`.
>
> Wait, if I change `fastapi/dependencies/models.py`, I should also check if `fastapi/routing.py` needs similar changes.
>
> Let's look at `fastapi/dependencies/models.py` again.
> The `_unwrapped_call` is used by `is_gen_callable`, `is_async_gen_callable`, and `is_coroutine_callable`.
>
> If we want to check if *any* level is async, we can't just return the final unwrapped call.
>
> Let's implement a helper that checks for async-ness by traversing the chain of `__wrapped__` and `partial`.
>
> ```python
> def is_async_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if iscoroutinefunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and iscoroutinefunction(dunder_call):
>                 return True
>         
>         # Try unwrapping
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         
>         # Try partial
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Wait, `inspect.unwrap` already follows `__wrapped__`.
>
> Let's see if I can implement this in `fastapi/dependencies/models.py` or a utility file.
> Since it's used in `models.py`, maybe I can add it there or in `fastapi/utils.py`.
>
> Actually, the problem statement mentions "path operations and dependencies".
> Path operations are handled in `fastapi/routing.py`.
> Dependencies are handled in `fastapi/dependencies/models.py` and `fastapi/dependencies/utils.py`.
>
> In `fastapi/routing.py`:
> ```python
>     f: Callable[[Request], Awaitable[Response]] = (
>         func if is_async_callable(func) else functools.partial(run_in_threadpool, func)  # type:ignore
>     )
> ```
> `is_async_callable` comes from `starlette._utils`. We might need to override it or use our own.
>
> Let's check `fastapi/dependencies/models.py` first.
>
> I will create a helper function to check if a callable is async, gen, or async gen, by traversing the chain.
>
> ```python
> def is_async_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if iscoroutinefunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and iscoroutinefunction(dunder_call):
>                 return True
>         
>         # Try unwrapping
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         
>         # Try partial
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Wait, if I use `inspect.unwrap(current)`, it already follows `__wrapped__` until the end.
> So `unwrapped = inspect.unwrap(current)` will give me the original function if it was wrapped multiple times with `@wraps`.
> But it won't handle `partial`.
>
> If I have `partial(wrap(func))`, `inspect.unwrap` on the partial will return the partial itself.
> Then I check if it's a partial, and get `wrap(func)`.
> Then I call `inspect.unwrap(wrap(func))` and get `func`.
>
> So the loop is necessary.
>
> Let's see where to put these helpers. `fastapi/utils.py` seems like a good place.
>
> Wait, I already tried to write to `fastapi/utils.py` but it was cut off. Let me try again, more carefully.
>
> I'll first check if `is_async_callable` is already defined in `fastapi/utils.py`. (It's not

**Call**

```bash
grep "def is_async_callable" fastapi/utils.py
```

**Result**

**error** · `error_type`: CommandError · `exit_code`: 1

### 17. `run_command` · call 12 · swe_toolkit_coder

_+355.5 s · 9,409 in / 1,006 out_

**Thought**

> Okay, it's not there.
>
> I will implement the helpers in `fastapi/utils.py` and then use them in `fastapi/dependencies/models.py` and `fastapi/routing.py`.
>
> Wait, `fastapi/routing.py` uses `is_async_callable` from `starlette._utils`. I should probably replace that import with my own if I want to fix it for path operations too.
>
> Let's implement the helpers in `fastapi/utils.py`.
>
> ```python
> import inspect
> import sys
> from functools import partial
>
> if sys.version_info >= (3, 13):
>     from inspect import iscoroutinefunction
> else:
>     from asyncio import iscoroutinefunction
>
> def is_async_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if iscoroutinefunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and iscoroutinefunction(dunder_call):
>                 return True
>         
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
>
> def is_async_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isasyncgenfunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and inspect.isasyncgenfunction(dunder_call):
>                 return True
>         
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
>
> def is_gen_callable(call: Any) -> bool:
>     current = call
>     while True:
>         if inspect.isgeneratorfunction(current):
>             return True
>         if not inspect.isroutine(current) and not inspect.isclass(current):
>             dunder_call = getattr(current, "__call__", None)
>             if dunder_call and inspect.isgeneratorfunction(dunder_call):
>                 return True
>         
>         unwrapped = inspect.unwrap(current)
>         if unwrapped is not current:
>             current = unwrapped
>             continue
>         
>         if isinstance(current, partial):
>             current = current.func
>             continue
>             
>         break
>     return False
> ```
>
> Now let's add these to `fastapi/utils.py`. I'll do it in smaller chunks.
>
> First, the imports.

**Call**

```bash
python3 -c "
import sys
with open('fastapi/utils.py', 'r') as f:
    lines = f.readlines()

# Add imports
new_imports = [
    'import inspect\n',
    'import sys\n',
    'from functools import partial\n',
]

# Find where to insert imports. After 'from typing_extensions import Literal'
insert_pos = -1
for i, line in enumerate(lines):
    if 'from typing_extensions import Literal' in line:
        insert_pos = i + 1
        break

if insert_pos != -1:
    lines[insert_pos:insert_pos] = new_imports

# Add the iscoroutinefunction compatibility
compat_code = [
    '\n',
    'if sys.version_info >= (3, 13):  # pragma: no cover\n',
    '    from inspect import iscoroutinefunction\n',
    'else:  # pragma: no cover\n',
    '    from asyncio import iscoroutinefunction\n',
    '\n',
]
lines[insert_pos + len(new_imports):insert_pos + len(new_imports)] = compat_code

with open('fastapi/utils.py', 'w') as f:
    f.writelines(lines)
"
```

**Result**

**ok** · `exit_code`: 0

### 18. `run_command` · call 13 · swe_toolkit_coder

_+379.9 s · 10,449 in / 843 out_

**Thought**

> Now I will add the helper functions to the end of `fastapi/utils.py`.

**Call**

```bash
python3 -c "
import sys
with open('fastapi/utils.py', 'r') as f:
    lines = f.readlines()

functions_code = [
    '\n',
    'def is_async_callable(call: Any) -> bool:\n',
    '    current = call\n',
    '    while True:\n',
    '        if iscoroutinefunction(current):\n',
    '            return True\n',
    '        if not inspect.isroutine(current) and not inspect.isclass(current):\n',
    '            dunder_call = getattr(current, \"__call__\", None)\n',
    '            if dunder_call and iscoroutinefunction(dunder_call):\n',
    '                return True\n',
    '        unwrapped = inspect.unwrap(current)\n',
    '        if unwrapped is not current:\n',
    '            current = unwrapped\n',
    '            continue\n',
    '        if isinstance(current, partial):\n',
    '            current = current.func\n',
    '            continue\n',
    '        break\n',
    '    return False\n',
    '\n',
    'def is_async_gen_callable(call: Any) -> bool:\n',
    '    current = call\n',
    '    while True:\n',
    '        if inspect.isasyncgenfunction(current):\n',
    '            return True\n',
    '        if not inspect.isroutine(current) and not inspect.isclass(current):\n',
    '            dunder_call = getattr(current, \"__call__\", None)\n',
    '            if dunder_call and inspect.isasyncgenfunction(dunder_call):\n',
    '                return True\n',
    '        unwrapped = inspect.unwrap(current)\n',
    '        if unwrapped is not current:\n',
    '            current = unwrapped\n',
    '            continue\n',
    '        if isinstance(current, partial):\n',
    '            current = current.func\n',
    '            continue\n',
    '        break\n',
    '    return False\n',
    '\n',
    'def is_gen_callable(call: Any) -> bool:\n',
    '    current = call\n',
    '    while True:\n',
    '        if inspect.isgeneratorfunction(current):\n',
    '            return True\n',
    '        if not inspect.isroutine(current) and not inspect.isclass(current):\n',
    '            dunder_call = getattr(current, \"__call__\", None)\n',
    '            if dunder_call and inspect.isgeneratorfunction(dunder_call):\n',
    '                return True\n',
    '        unwrapped = inspect.unwrap(current)\n',
    '        if unwrapped is not current:\n',
    '            current = unwrapped\n',
    '            continue\n',
    '        if isinstance(current, partial):\n',
    '            current = current.func\n',
    '            continue\n',
    '        break\n',
    '    return False\n',
]
lines.extend(functions_code)

with open('fastapi/utils.py', 'w') as f:
    f.writelines(lines)
"
```

**Result**

**ok** · `exit_code`: 0

### 19. `edit_file` · call 14 · swe_toolkit_coder

_+393.1 s · 11,326 in / 432 out_

**Thought**

> Now I need to update `fastapi/dependencies/models.py` to use these helpers.
>
> Current `fastapi/dependencies/models.py`:
> ```python
>     @cached_property
>     def is_gen_callable(self) -> bool:
>         if inspect.isgeneratorfunction(self._unwrapped_call):
>             return True
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return inspect.isgeneratorfunction(dunder_call)
>
>     @cached_property
>     def is_async_gen_callable(self) -> bool:
>         if inspect.isasyncgenfunction(self._unwrapped_call):
>             return True
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return inspect.isasyncgenfunction(dunder_call)
>
>     @cached_property
>     def is_coroutine_callable(self) -> bool:
>         if inspect.isroutine(self._unwrapped_call):
>             return iscoroutinefunction(self._unwrapped_call)
>         if inspect.isclass(self._unwrapped_call):
>             return False
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return iscoroutinefunction(dunder_call)
> ```
>
> I will replace these with calls to the helpers in `fastapi.utils`.
>
> First, I need to import the helpers in `fastapi/dependencies/models.py`.

**Call**

`filepath`: `"fastapi/dependencies/models.py"`

`new_string`: `"from fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable"`

`old_string`: `"from fastapi.types import DependencyCacheKey"`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `occurrences`: 1 · `strategy`: "exact" · `is_truncated`: false

diff:

```diff
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -6,7 +6,7 @@
 
 from fastapi._compat import ModelField
 from fastapi.security.base import SecurityBase
-from fastapi.types import DependencyCacheKey
+from fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable
 from typing_extensions import Literal
 
 if sys.version_info >= (3, 13):  # pragma: no cover
```

### 20. `edit_file` · call 15 · swe_toolkit_coder

_+397.0 s · 11,945 in / 129 out_

**Thought**

> Wait, I replaced `from fastapi.types import DependencyCacheKey`. I should have added the import, not replaced it.
>
> Let me fix that.

**Call**

`filepath`: `"fastapi/dependencies/models.py"`

`new_string`: `"from fastapi.types import DependencyCacheKey\\nfrom fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable"`

`old_string`: `"from fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable"`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `occurrences`: 1 · `strategy`: "exact" · `is_truncated`: false

diff:

```diff
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -6,7 +6,7 @@
 
 from fastapi._compat import ModelField
 from fastapi.security.base import SecurityBase
-from fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable
+from fastapi.types import DependencyCacheKey\nfrom fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable
 from typing_extensions import Literal
 
 if sys.version_info >= (3, 13):  # pragma: no cover
```

### 21. `edit_file` · call 16 · swe_toolkit_coder

_+401.0 s · 12,288 in / 128 out_

**Thought**

> I messed up the `new_string` with a `\\n`. Let me fix it.

**Call**

`filepath`: `"fastapi/dependencies/models.py"`

`new_string`:

```python
from fastapi.types import DependencyCacheKey
from fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable
```

`old_string`: `"from fastapi.types import DependencyCacheKey\\nfrom fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable"`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `occurrences`: 1 · `strategy`: "exact" · `is_truncated`: false

diff:

```diff
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -6,7 +6,8 @@
 
 from fastapi._compat import ModelField
 from fastapi.security.base import SecurityBase
-from fastapi.types import DependencyCacheKey\nfrom fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable
+from fastapi.types import DependencyCacheKey
+from fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable
 from typing_extensions import Literal
 
 if sys.version_info >= (3, 13):  # pragma: no cover
```

## Grader

Resolved: **no**, exit code 1.

```text
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/class-instance-async-wrapped-dependency/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/class-instance-wrapped-gen-dependency/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/class-instance-async-wrapped-gen-dependency/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-gen-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-class-instance-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-class-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-endpoint-async-wrapper/]
8 failed, 20 passed in 2.43s
```

<details><summary>Full test output</summary>

```text
STDOUT:
..........F.F.F....FF..F.FF.                                             [100%]
=================================== FAILURES ===================================
_______ test_class_dependency[/class-instance-async-wrapped-dependency/] _______

obj = <coroutine object ClassInstanceAsyncWrappedDep.__call__ at 0x7936d4bac340>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
>           data = dict(obj)
                   ^^^^^^^^^
E           TypeError: 'coroutine' object is not iterable

fastapi/encoders.py:337: TypeError

During handling of the above exception, another exception occurred:

obj = <coroutine object ClassInstanceAsyncWrappedDep.__call__ at 0x7936d4bac340>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
>               data = vars(obj)
                       ^^^^^^^^^
E               TypeError: vars() argument must have __dict__ attribute

fastapi/encoders.py:342: TypeError

The above exception was the direct cause of the following exception:

route = '/class-instance-async-wrapped-dependency/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
>       response = client.get(route)
                   ^^^^^^^^^^^^^^^^^

tests/test_dependency_wrapped.py:447: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/testclient.py:473: in get
    return super().get(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1053: in get
    return self.request(
../venv/lib/python3.12/site-packages/starlette/testclient.py:445: in request
    return super().request(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:914: in send
    response = self._send_handling_auth(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
../venv/lib/python3.12/site-packages/starlette/testclient.py:348: in handle_request
    raise exc
../venv/lib/python3.12/site-packages/starlette/testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:338: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:401: in __get_result
    raise self._exception
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:263: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
fastapi/applications.py:1139: in __call__
    await super().__call__(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/applications.py:107: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:186: in __call__
    raise exc
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:164: in __call__
    await self.app(scope, receive, _send)
../venv/lib/python3.12/site-packages/starlette/middleware/exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/middleware/asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:716: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:736: in app
    await route.handle(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:290: in handle
    await self.app(scope, receive, send)
fastapi/routing.py:119: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/routing.py:105: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
fastapi/routing.py:407: in app
    content = await serialize_response(
fastapi/routing.py:273: in serialize_response
    return jsonable_encoder(response_content)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

obj = <coroutine object ClassInstanceAsyncWrappedDep.__call__ at 0x7936d4bac340>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
                data = vars(obj)
            except Exception as e:
                errors.append(e)
>               raise ValueError(errors) from e
E               ValueError: [TypeError("'coroutine' object is not iterable"), TypeError('vars() argument must have __dict__ attribute')]

fastapi/encoders.py:345: ValueError
________ test_class_dependency[/class-instance-wrapped-gen-dependency/] ________

route = '/class-instance-wrapped-gen-dependency/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
        response = client.get(route)
        assert response.status_code == 200, response.text
>       assert response.json() is True
E       assert [True] is True
E        +  where [True] = json()
E        +    where json = <Response [200 OK]>.json

tests/test_dependency_wrapped.py:449: AssertionError
_____ test_class_dependency[/class-instance-async-wrapped-gen-dependency/] _____

obj = <async_generator object ClassInstanceAsyncWrappedGenDep.__call__ at 0x7936d4bae440>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
>           data = dict(obj)
                   ^^^^^^^^^
E           TypeError: 'async_generator' object is not iterable

fastapi/encoders.py:337: TypeError

During handling of the above exception, another exception occurred:

obj = <async_generator object ClassInstanceAsyncWrappedGenDep.__call__ at 0x7936d4bae440>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
>               data = vars(obj)
                       ^^^^^^^^^
E               TypeError: vars() argument must have __dict__ attribute

fastapi/encoders.py:342: TypeError

The above exception was the direct cause of the following exception:

route = '/class-instance-async-wrapped-gen-dependency/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
>       response = client.get(route)
                   ^^^^^^^^^^^^^^^^^

tests/test_dependency_wrapped.py:447: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/testclient.py:473: in get
    return super().get(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1053: in get
    return self.request(
../venv/lib/python3.12/site-packages/starlette/testclient.py:445: in request
    return super().request(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:914: in send
    response = self._send_handling_auth(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
../venv/lib/python3.12/site-packages/starlette/testclient.py:348: in handle_request
    raise exc
../venv/lib/python3.12/site-packages/starlette/testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:338: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:401: in __get_result
    raise self._exception
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:263: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
fastapi/applications.py:1139: in __call__
    await super().__call__(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/applications.py:107: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:186: in __call__
    raise exc
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:164: in __call__
    await self.app(scope, receive, _send)
../venv/lib/python3.12/site-packages/starlette/middleware/exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/middleware/asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:716: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:736: in app
    await route.handle(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:290: in handle
    await self.app(scope, receive, send)
fastapi/routing.py:119: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/routing.py:105: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
fastapi/routing.py:407: in app
    content = await serialize_response(
fastapi/routing.py:273: in serialize_response
    return jsonable_encoder(response_content)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

obj = <async_generator object ClassInstanceAsyncWrappedGenDep.__call__ at 0x7936d4bae440>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
                data = vars(obj)
            except Exception as e:
                errors.append(e)
>               raise ValueError(errors) from e
E               ValueError: [TypeError("'async_generator' object is not iterable"), TypeError('vars() argument must have __dict__ attribute')]

fastapi/encoders.py:345: ValueError
__________ test_class_dependency[/wrapped-dependency-async-wrapper/] ___________

obj = <coroutine object wrapped_dependency_async_wrapper at 0x7936d4c18130>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
>           data = dict(obj)
                   ^^^^^^^^^
E           TypeError: 'coroutine' object is not iterable

fastapi/encoders.py:337: TypeError

During handling of the above exception, another exception occurred:

obj = <coroutine object wrapped_dependency_async_wrapper at 0x7936d4c18130>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
>               data = vars(obj)
                       ^^^^^^^^^
E               TypeError: vars() argument must have __dict__ attribute

fastapi/encoders.py:342: TypeError

The above exception was the direct cause of the following exception:

route = '/wrapped-dependency-async-wrapper/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
>       response = client.get(route)
                   ^^^^^^^^^^^^^^^^^

tests/test_dependency_wrapped.py:447: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/testclient.py:473: in get
    return super().get(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1053: in get
    return self.request(
../venv/lib/python3.12/site-packages/starlette/testclient.py:445: in request
    return super().request(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:914: in send
    response = self._send_handling_auth(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
../venv/lib/python3.12/site-packages/starlette/testclient.py:348: in handle_request
    raise exc
../venv/lib/python3.12/site-packages/starlette/testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:338: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:401: in __get_result
    raise self._exception
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:263: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
fastapi/applications.py:1139: in __call__
    await super().__call__(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/applications.py:107: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:186: in __call__
    raise exc
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:164: in __call__
    await self.app(scope, receive, _send)
../venv/lib/python3.12/site-packages/starlette/middleware/exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/middleware/asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:716: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:736: in app
    await route.handle(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:290: in handle
    await self.app(scope, receive, send)
fastapi/routing.py:119: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/routing.py:105: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
fastapi/routing.py:407: in app
    content = await serialize_response(
fastapi/routing.py:273: in serialize_response
    return jsonable_encoder(response_content)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

obj = <coroutine object wrapped_dependency_async_wrapper at 0x7936d4c18130>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
                data = vars(obj)
            except Exception as e:
                errors.append(e)
>               raise ValueError(errors) from e
E               ValueError: [TypeError("'coroutine' object is not iterable"), TypeError('vars() argument must have __dict__ attribute')]

fastapi/encoders.py:345: ValueError
________ test_class_dependency[/wrapped-gen-dependency-async-wrapper/] _________

cm = <contextlib._GeneratorContextManager object at 0x7936d4c814c0>

    @asynccontextmanager
    async def contextmanager_in_threadpool(
        cm: ContextManager[_T],
    ) -> AsyncGenerator[_T, None]:
        # blocking __exit__ from running waiting on a free thread
        # can create race conditions/deadlocks if the context manager itself
        # has its own internal pool (e.g. a database connection pool)
        # to avoid this we let __exit__ run without a capacity limit
        # since we're creating a new limiter for each call, any non-zero limit
        # works (1 is arbitrary)
        exit_limiter = CapacityLimiter(1)
        try:
>           yield await run_in_threadpool(cm.__enter__)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

fastapi/concurrency.py:27: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/concurrency.py:32: in run_in_threadpool
    return await anyio.to_thread.run_sync(func)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/anyio/to_thread.py:65: in run_sync
    return await get_async_backend().run_sync_in_worker_thread(
/kaggle/working/scorer_site_fastapi/anyio/_backends/_asyncio.py:2641: in run_sync_in_worker_thread
    return await future
           ^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/anyio/_backends/_asyncio.py:1033: in run
    result = context.run(func, *args)
             ^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <contextlib._GeneratorContextManager object at 0x7936d4c814c0>

    def __enter__(self):
        # do not keep args and kwds alive unnecessarily
        # they are only needed for recreation, which is not possible anymore
        del self.args, self.kwds, self.func
        try:
>           return next(self.gen)
                   ^^^^^^^^^^^^^^
E           TypeError: 'async_generator' object is not an iterator

/usr/lib/python3.12/contextlib.py:137: TypeError

During handling of the above exception, another exception occurred:

route = '/wrapped-gen-dependency-async-wrapper/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
>       response = client.get(route)
                   ^^^^^^^^^^^^^^^^^

tests/test_dependency_wrapped.py:447: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/testclient.py:473: in get
    return super().get(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1053: in get
    return self.request(
../venv/lib/python3.12/site-packages/starlette/testclient.py:445: in request
    return super().request(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:914: in send
    response = self._send_handling_auth(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
../venv/lib/python3.12/site-packages/starlette/testclient.py:348: in handle_request
    raise exc
../venv/lib/python3.12/site-packages/starlette/testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:338: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:401: in __get_result
    raise self._exception
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:263: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
fastapi/applications.py:1139: in __call__
    await super().__call__(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/applications.py:107: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:186: in __call__
    raise exc
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:164: in __call__
    await self.app(scope, receive, _send)
../venv/lib/python3.12/site-packages/starlette/middleware/exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/middleware/asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:716: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:736: in app
    await route.handle(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:290: in handle
    await self.app(scope, receive, send)
fastapi/routing.py:119: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/routing.py:105: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
fastapi/routing.py:375: in app
    solved_result = await solve_dependencies(
fastapi/dependencies/utils.py:641: in solve_dependencies
    solved = await _solve_generator(
fastapi/dependencies/utils.py:555: in _solve_generator
    return await stack.enter_async_context(cm)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/contextlib.py:659: in enter_async_context
    result = await _enter(cm)
             ^^^^^^^^^^^^^^^^
/usr/lib/python3.12/contextlib.py:210: in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
fastapi/concurrency.py:30: in contextmanager_in_threadpool
    await anyio.to_thread.run_sync(
/kaggle/working/scorer_site_fastapi/anyio/to_thread.py:65: in run_sync
    return await get_async_backend().run_sync_in_worker_thread(
/kaggle/working/scorer_site_fastapi/anyio/_backends/_asyncio.py:2641: in run_sync_in_worker_thread
    return await future
           ^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/anyio/_backends/_asyncio.py:1033: in run
    result = context.run(func, *args)
             ^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <contextlib._GeneratorContextManager object at 0x7936d4c814c0>
typ = <class 'TypeError'>
value = TypeError("'async_generator' object is not an iterator")
traceback = <traceback object at 0x7936d4362600>

    def __exit__(self, typ, value, traceback):
        if typ is None:
            try:
                next(self.gen)
            except StopIteration:
                return False
            else:
                try:
                    raise RuntimeError("generator didn't stop")
                finally:
                    self.gen.close()
        else:
            if value is None:
                # Need to force instantiation so we can reliably
                # tell if we get the same exception back
                value = typ()
            try:
>               self.gen.throw(value)
                ^^^^^^^^^^^^^^
E               AttributeError: 'async_generator' object has no attribute 'throw'. Did you mean: 'athrow'?

/usr/lib/python3.12/contextlib.py:158: AttributeError
___ test_class_dependency[/wrapped-class-instance-dependency-async-wrapper/] ___

obj = <coroutine object noop_wrap_async.<locals>.wrapper at 0x7936d4c19120>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
>           data = dict(obj)
                   ^^^^^^^^^
E           TypeError: 'coroutine' object is not iterable

fastapi/encoders.py:337: TypeError

During handling of the above exception, another exception occurred:

obj = <coroutine object noop_wrap_async.<locals>.wrapper at 0x7936d4c19120>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
>               data = vars(obj)
                       ^^^^^^^^^
E               TypeError: vars() argument must have __dict__ attribute

fastapi/encoders.py:342: TypeError

The above exception was the direct cause of the following exception:

route = '/wrapped-class-instance-dependency-async-wrapper/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
>       response = client.get(route)
                   ^^^^^^^^^^^^^^^^^

tests/test_dependency_wrapped.py:447: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/testclient.py:473: in get
    return super().get(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1053: in get
    return self.request(
../venv/lib/python3.12/site-packages/starlette/testclient.py:445: in request
    return super().request(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:914: in send
    response = self._send_handling_auth(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
../venv/lib/python3.12/site-packages/starlette/testclient.py:348: in handle_request
    raise exc
../venv/lib/python3.12/site-packages/starlette/testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:338: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:401: in __get_result
    raise self._exception
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:263: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
fastapi/applications.py:1139: in __call__
    await super().__call__(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/applications.py:107: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:186: in __call__
    raise exc
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:164: in __call__
    await self.app(scope, receive, _send)
../venv/lib/python3.12/site-packages/starlette/middleware/exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/middleware/asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:716: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:736: in app
    await route.handle(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:290: in handle
    await self.app(scope, receive, send)
fastapi/routing.py:119: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/routing.py:105: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
fastapi/routing.py:407: in app
    content = await serialize_response(
fastapi/routing.py:273: in serialize_response
    return jsonable_encoder(response_content)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

obj = <coroutine object noop_wrap_async.<locals>.wrapper at 0x7936d4c19120>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
                data = vars(obj)
            except Exception as e:
                errors.append(e)
>               raise ValueError(errors) from e
E               ValueError: [TypeError("'coroutine' object is not iterable"), TypeError('vars() argument must have __dict__ attribute')]

fastapi/encoders.py:345: ValueError
_______ test_class_dependency[/wrapped-class-dependency-async-wrapper/] ________

route = '/wrapped-class-dependency-async-wrapper/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
>       response = client.get(route)
                   ^^^^^^^^^^^^^^^^^

tests/test_dependency_wrapped.py:447: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/testclient.py:473: in get
    return super().get(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1053: in get
    return self.request(
../venv/lib/python3.12/site-packages/starlette/testclient.py:445: in request
    return super().request(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:914: in send
    response = self._send_handling_auth(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
../venv/lib/python3.12/site-packages/starlette/testclient.py:348: in handle_request
    raise exc
../venv/lib/python3.12/site-packages/starlette/testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:338: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:401: in __get_result
    raise self._exception
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:263: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
fastapi/applications.py:1139: in __call__
    await super().__call__(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/applications.py:107: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:186: in __call__
    raise exc
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:164: in __call__
    await self.app(scope, receive, _send)
../venv/lib/python3.12/site-packages/starlette/middleware/exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/middleware/asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:716: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:736: in app
    await route.handle(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:290: in handle
    await self.app(scope, receive, send)
fastapi/routing.py:119: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/routing.py:105: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
fastapi/routing.py:385: in app
    raw_response = await run_endpoint_function(
fastapi/routing.py:284: in run_endpoint_function
    return await dependant.call(**values)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

value = <coroutine object ClassDep at 0x7936d4c88040>

    @app.get("/wrapped-class-dependency-async-wrapper/")
    async def get_wrapped_class_dependency_async_wrapper(
        value: ClassDep = Depends(wrapped_class_dep_async_wrapper),
    ):
>       return value.value
               ^^^^^^^^^^^
E       AttributeError: 'coroutine' object has no attribute 'value'

tests/test_dependency_wrapped.py:395: AttributeError
___________ test_class_dependency[/wrapped-endpoint-async-wrapper/] ____________

obj = <coroutine object get_wrapped_endpoint_async_wrapper at 0x7936d4c1b6a0>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
>           data = dict(obj)
                   ^^^^^^^^^
E           TypeError: 'coroutine' object is not iterable

fastapi/encoders.py:337: TypeError

During handling of the above exception, another exception occurred:

obj = <coroutine object get_wrapped_endpoint_async_wrapper at 0x7936d4c1b6a0>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
>               data = vars(obj)
                       ^^^^^^^^^
E               TypeError: vars() argument must have __dict__ attribute

fastapi/encoders.py:342: TypeError

The above exception was the direct cause of the following exception:

route = '/wrapped-endpoint-async-wrapper/'

    @pytest.mark.parametrize(
        "route",
        [
            "/wrapped-dependency/",
            "/wrapped-gen-dependency/",
            "/async-wrapped-dependency/",
            "/async-wrapped-gen-dependency/",
            "/wrapped-class-instance-dependency/",
            "/wrapped-class-instance-async-dependency/",
            "/wrapped-class-instance-gen-dependency/",
            "/wrapped-class-instance-async-gen-dependency/",
            "/class-instance-wrapped-dependency/",
            "/class-instance-wrapped-async-dependency/",
            "/class-instance-async-wrapped-dependency/",
            "/class-instance-async-wrapped-async-dependency/",
            "/class-instance-wrapped-gen-dependency/",
            "/class-instance-wrapped-async-gen-dependency/",
            "/class-instance-async-wrapped-gen-dependency/",
            "/class-instance-async-wrapped-gen-async-dependency/",
            "/wrapped-class-dependency/",
            "/wrapped-endpoint/",
            "/async-wrapped-endpoint/",
            "/wrapped-dependency-async-wrapper/",
            "/wrapped-gen-dependency-async-wrapper/",
            "/async-wrapped-dependency-async-wrapper/",
            "/async-wrapped-gen-dependency-async-wrapper/",
            "/wrapped-class-instance-dependency-async-wrapper/",
            "/wrapped-class-instance-async-dependency-async-wrapper/",
            "/wrapped-class-dependency-async-wrapper/",
            "/wrapped-endpoint-async-wrapper/",
            "/async-wrapped-endpoint-async-wrapper/",
        ],
    )
    def test_class_dependency(route):
>       response = client.get(route)
                   ^^^^^^^^^^^^^^^^^

tests/test_dependency_wrapped.py:447: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
../venv/lib/python3.12/site-packages/starlette/testclient.py:473: in get
    return super().get(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1053: in get
    return self.request(
../venv/lib/python3.12/site-packages/starlette/testclient.py:445: in request
    return super().request(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:825: in request
    return self.send(request, auth=auth, follow_redirects=follow_redirects)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:914: in send
    response = self._send_handling_auth(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:942: in _send_handling_auth
    response = self._send_handling_redirects(
/kaggle/working/scorer_site_fastapi/httpx/_client.py:979: in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/kaggle/working/scorer_site_fastapi/httpx/_client.py:1014: in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
../venv/lib/python3.12/site-packages/starlette/testclient.py:348: in handle_request
    raise exc
../venv/lib/python3.12/site-packages/starlette/testclient.py:345: in handle_request
    portal.call(self.app, scope, receive, send)
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:338: in call
    return cast(T_Retval, self.start_task_soon(func, *args).result())
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:456: in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
/usr/lib/python3.12/concurrent/futures/_base.py:401: in __get_result
    raise self._exception
/kaggle/working/scorer_site_fastapi/anyio/from_thread.py:263: in _call_func
    retval = await retval_or_awaitable
             ^^^^^^^^^^^^^^^^^^^^^^^^^
fastapi/applications.py:1139: in __call__
    await super().__call__(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/applications.py:107: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:186: in __call__
    raise exc
../venv/lib/python3.12/site-packages/starlette/middleware/errors.py:164: in __call__
    await self.app(scope, receive, _send)
../venv/lib/python3.12/site-packages/starlette/middleware/exceptions.py:63: in __call__
    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/middleware/asyncexitstack.py:18: in __call__
    await self.app(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:716: in __call__
    await self.middleware_stack(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:736: in app
    await route.handle(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/routing.py:290: in handle
    await self.app(scope, receive, send)
fastapi/routing.py:119: in app
    await wrap_app_handling_exceptions(app, request)(scope, receive, send)
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:53: in wrapped_app
    raise exc
../venv/lib/python3.12/site-packages/starlette/_exception_handler.py:42: in wrapped_app
    await app(scope, receive, sender)
fastapi/routing.py:105: in app
    response = await f(request)
               ^^^^^^^^^^^^^^^^
fastapi/routing.py:407: in app
    content = await serialize_response(
fastapi/routing.py:273: in serialize_response
    return jsonable_encoder(response_content)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

obj = <coroutine object get_wrapped_endpoint_async_wrapper at 0x7936d4c1b6a0>
include = None, exclude = None, by_alias = True, exclude_unset = False
exclude_defaults = False, exclude_none = False, custom_encoder = {}
sqlalchemy_safe = True

    def jsonable_encoder(
        obj: Annotated[
            Any,
            Doc(
                """
                The input object to convert to JSON.
                """
            ),
        ],
        include: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `include` parameter, passed to Pydantic models to set the
                fields to include.
                """
            ),
        ] = None,
        exclude: Annotated[
            Optional[IncEx],
            Doc(
                """
                Pydantic's `exclude` parameter, passed to Pydantic models to set the
                fields to exclude.
                """
            ),
        ] = None,
        by_alias: Annotated[
            bool,
            Doc(
                """
                Pydantic's `by_alias` parameter, passed to Pydantic models to define if
                the output should use the alias names (when provided) or the Python
                attribute names. In an API, if you set an alias, it's probably because you
                want to use it in the result, so you probably want to leave this set to
                `True`.
                """
            ),
        ] = True,
        exclude_unset: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_unset` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that were not explicitly
                set (and that only had their default values).
                """
            ),
        ] = False,
        exclude_defaults: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_defaults` parameter, passed to Pydantic models to define
                if it should exclude from the output the fields that had the same default
                value, even when they were explicitly set.
                """
            ),
        ] = False,
        exclude_none: Annotated[
            bool,
            Doc(
                """
                Pydantic's `exclude_none` parameter, passed to Pydantic models to define
                if it should exclude from the output any fields that have a `None` value.
                """
            ),
        ] = False,
        custom_encoder: Annotated[
            Optional[Dict[Any, Callable[[Any], Any]]],
            Doc(
                """
                Pydantic's `custom_encoder` parameter, passed to Pydantic models to define
                a custom encoder.
                """
            ),
        ] = None,
        sqlalchemy_safe: Annotated[
            bool,
            Doc(
                """
                Exclude from the output any fields that start with the name `_sa`.
    
                This is mainly a hack for compatibility with SQLAlchemy objects, they
                store internal SQLAlchemy-specific state in attributes named with `_sa`,
                and those objects can't (and shouldn't be) serialized to JSON.
                """
            ),
        ] = True,
    ) -> Any:
        """
        Convert any object to something that can be encoded in JSON.
    
        This is used internally by FastAPI to make sure anything you return can be
        encoded as JSON before it is sent to the client.
    
        You can also use it yourself, for example to convert objects before saving them
        in a database that supports only JSON.
    
        Read more about it in the
        [FastAPI docs for JSON Compatible Encoder](https://fastapi.tiangolo.com/tutorial/encoder/).
        """
        custom_encoder = custom_encoder or {}
        if custom_encoder:
            if type(obj) in custom_encoder:
                return custom_encoder[type(obj)](obj)
            else:
                for encoder_type, encoder_instance in custom_encoder.items():
                    if isinstance(obj, encoder_type):
                        return encoder_instance(obj)
        if include is not None and not isinstance(include, (set, dict)):
            include = set(include)
        if exclude is not None and not isinstance(exclude, (set, dict)):
            exclude = set(exclude)
        if isinstance(obj, (BaseModel, may_v1.BaseModel)):
            # TODO: remove when deprecating Pydantic v1
            encoders: Dict[Any, Any] = {}
            if isinstance(obj, may_v1.BaseModel):
                encoders = getattr(obj.__config__, "json_encoders", {})  # type: ignore[attr-defined]
                if custom_encoder:
                    encoders = {**encoders, **custom_encoder}
            obj_dict = _model_dump(
                obj,
                mode="json",
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
            )
            if "__root__" in obj_dict:
                obj_dict = obj_dict["__root__"]
            return jsonable_encoder(
                obj_dict,
                exclude_none=exclude_none,
                exclude_defaults=exclude_defaults,
                # TODO: remove when deprecating Pydantic v1
                custom_encoder=encoders,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if dataclasses.is_dataclass(obj):
            assert not isinstance(obj, type)
            obj_dict = dataclasses.asdict(obj)
            return jsonable_encoder(
                obj_dict,
                include=include,
                exclude=exclude,
                by_alias=by_alias,
                exclude_unset=exclude_unset,
                exclude_defaults=exclude_defaults,
                exclude_none=exclude_none,
                custom_encoder=custom_encoder,
                sqlalchemy_safe=sqlalchemy_safe,
            )
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, PurePath):
            return str(obj)
        if isinstance(obj, (str, int, float, type(None))):
            return obj
        if _is_undefined(obj):
            return None
        if isinstance(obj, dict):
            encoded_dict = {}
            allowed_keys = set(obj.keys())
            if include is not None:
                allowed_keys &= set(include)
            if exclude is not None:
                allowed_keys -= set(exclude)
            for key, value in obj.items():
                if (
                    (
                        not sqlalchemy_safe
                        or (not isinstance(key, str))
                        or (not key.startswith("_sa"))
                    )
                    and (value is not None or not exclude_none)
                    and key in allowed_keys
                ):
                    encoded_key = jsonable_encoder(
                        key,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_value = jsonable_encoder(
                        value,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                    encoded_dict[encoded_key] = encoded_value
            return encoded_dict
        if isinstance(obj, (list, set, frozenset, GeneratorType, tuple, deque)):
            encoded_list = []
            for item in obj:
                encoded_list.append(
                    jsonable_encoder(
                        item,
                        include=include,
                        exclude=exclude,
                        by_alias=by_alias,
                        exclude_unset=exclude_unset,
                        exclude_defaults=exclude_defaults,
                        exclude_none=exclude_none,
                        custom_encoder=custom_encoder,
                        sqlalchemy_safe=sqlalchemy_safe,
                    )
                )
            return encoded_list
    
        if type(obj) in ENCODERS_BY_TYPE:
            return ENCODERS_BY_TYPE[type(obj)](obj)
        for encoder, classes_tuple in encoders_by_class_tuples.items():
            if isinstance(obj, classes_tuple):
                return encoder(obj)
    
        try:
            data = dict(obj)
        except Exception as e:
            errors: List[Exception] = []
            errors.append(e)
            try:
                data = vars(obj)
            except Exception as e:
                errors.append(e)
>               raise ValueError(errors) from e
E               ValueError: [TypeError("'coroutine' object is not iterable"), TypeError('vars() argument must have __dict__ attribute')]

fastapi/encoders.py:345: ValueError
- generated xml file: /tmp/swegemma_sandbox_9f2fbd2e-789_xlxer765/tmp/_swegemma_junit_24c187780df6.xml -
=========================== short test summary info ============================
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/class-instance-async-wrapped-dependency/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/class-instance-wrapped-gen-dependency/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/class-instance-async-wrapped-gen-dependency/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-gen-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-class-instance-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-class-dependency-async-wrapper/]
FAILED tests/test_dependency_wrapped.py::test_class_dependency[/wrapped-endpoint-async-wrapper/]
8 failed, 20 passed in 2.43s

STDERR:
/kaggle/working/scorer_site_fastapi/_pytest/unraisableexception.py:33: RuntimeWarning: coroutine 'ClassDep' was never awaited
  gc.collect()
RuntimeWarning: Enable tracemalloc to get the object allocation traceback
/kaggle/working/scorer_site_fastapi/_pytest/unraisableexception.py:33: RuntimeWarning: coroutine 'get_wrapped_endpoint_async_wrapper' was never awaited
  gc.collect()
RuntimeWarning: Enable tracemalloc to get the object allocation traceback
```

</details>

## Submitted patch

```diff
diff --git a/fastapi/dependencies/models.py b/fastapi/dependencies/models.py
index 2a4d9a01..7fd851c7 100644
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -7,6 +7,7 @@ from typing import Any, Callable, List, Optional, Sequence, Union
 from fastapi._compat import ModelField
 from fastapi.security.base import SecurityBase
 from fastapi.types import DependencyCacheKey
+from fastapi.utils import is_async_callable, is_async_gen_callable, is_gen_callable
 from typing_extensions import Literal
 
 if sys.version_info >= (3, 13):  # pragma: no cover
diff --git a/fastapi/utils.py b/fastapi/utils.py
index b3b89ed2..543266e0 100644
--- a/fastapi/utils.py
+++ b/fastapi/utils.py
@@ -31,6 +31,15 @@ from fastapi.datastructures import DefaultPlaceholder, DefaultType
 from pydantic import BaseModel
 from pydantic.fields import FieldInfo
 from typing_extensions import Literal
+import inspect
+import sys
+from functools import partial
+
+if sys.version_info >= (3, 13):  # pragma: no cover
+    from inspect import iscoroutinefunction
+else:  # pragma: no cover
+    from asyncio import iscoroutinefunction
+
 
 if TYPE_CHECKING:  # pragma: nocover
     from .routing import APIRoute
@@ -258,3 +267,60 @@ def get_value_or_default(
         if not isinstance(item, DefaultPlaceholder):
             return item
     return first_item
+
+def is_async_callable(call: Any) -> bool:
+    current = call
+    while True:
+        if iscoroutinefunction(current):
+            return True
+        if not inspect.isroutine(current) and not inspect.isclass(current):
+            dunder_call = getattr(current, "__call__", None)
+            if dunder_call and iscoroutinefunction(dunder_call):
+                return True
+        unwrapped = inspect.unwrap(current)
+        if unwrapped is not current:
+            current = unwrapped
+            continue
+        if isinstance(current, partial):
+            current = current.func
+            continue
+        break
+    return False
+
+def is_async_gen_callable(call: Any) -> bool:
+    current = call
+    while True:
+        if inspect.isasyncgenfunction(current):
+            return True
+        if not inspect.isroutine(current) and not inspect.isclass(current):
+            dunder_call = getattr(current, "__call__", None)
+            if dunder_call and inspect.isasyncgenfunction(dunder_call):
+                return True
+        unwrapped = inspect.unwrap(current)
+        if unwrapped is not current:
+            current = unwrapped
+            continue
+        if isinstance(current, partial):
+            current = current.func
+            continue
+        break
+    return False
+
+def is_gen_callable(call: Any) -> bool:
+    current = call
+    while True:
+        if inspect.isgeneratorfunction(current):
+            return True
+        if not inspect.isroutine(current) and not inspect.isclass(current):
+            dunder_call = getattr(current, "__call__", None)
+            if dunder_call and inspect.isgeneratorfunction(dunder_call):
+                return True
+        unwrapped = inspect.unwrap(current)
+        if unwrapped is not current:
+            current = unwrapped
+            continue
+        if isinstance(current, partial):
+            current = current.func
+            continue
+        break
+    return False
```
