# Arm D, 30 tasks: fastapi_9753

| | |
| :--- | :--- |
| Repository | fastapi/fastapi |
| Resolved | **yes** |
| Stop reason | submitted |
| Counted tool calls | 26 |
| First source edit (call #) | 21 |
| Malformed calls | 3 |
| Compactions | 0 |
| Agent seconds | 226.1 |
| Hidden-test exit code | 0 |

## Task prompt

<details><summary>Show the full prompt</summary>

````text
You are evaluating a software engineering task for repository fastapi/fastapi.

Problem Statement:
✨ Allow using dependables with `functools.partial()`

Discussion: https://github.com/tiangolo/fastapi/discussions/9744

Using `functools.partial()` with dependables feels like a very obvious idiom. `partial()` already works for dependables that are plain function, but it doesn't work consistently, partial of async and callable classes didn't work consistently.

This PR makes partial() work consistently in all combinations.

test_dependency_class.py have been renamed to test_dependency_types.py to reflect its bigger scope now.

There's quite a bit of repetition in the tests, part of me wants to just refactor those; but another part of me also wants to keep the tests simple.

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

_+1.7 s · 2,290 in / 31 out_

**Call**

`file_path`: `"scripts/install.py"`

`skill_name`: `"toolkit"`

**Result**

**success** · `skill_name`: "toolkit" · `file_path`: "scripts/install.py"

stdout:

```text
TOOLKIT READY in /tmp/swegemma_sandbox_377147a6-1ee_im7b4d49/workspace/.git/g4t: check.py, outline.py, finish.py
```

### 2. Final reply · toolkit_installer

_+2.1 s · 2,420 in / 6 out_

> done

### 3. `run_command` · call 2 · swe_toolkit_coder

_+6.9 s · 3,259 in / 140 out_

**Thought**

> The user wants to allow using `functools.partial()` with dependables in FastAPI.
> The problem statement mentions that `partial()` already works for plain functions, but not consistently for async functions and callable classes.
>
> I need to find where FastAPI handles dependencies and how it determines if something is a "dependable".
> Looking at the file structure, `fastapi/dependencies/utils.py` seems like a good place to start.
>
> Let's search for "dependable" or where dependencies are processed.

**Call**

```bash
grep -rn "dependable" fastapi/dependencies | head -n 20
```

**Result**

**ok** · `exit_code`: 0

### 4. `run_command` · call 3 · swe_toolkit_coder

_+9.5 s · 3,434 in / 95 out_

**Thought**

> Okay, "dependable" might not be the exact term used in the code. Let's search for where dependencies are resolved or handled.
> `fastapi/routing.py` or `fastapi/dependencies/utils.py` are likely candidates.
>
> Let's look at `fastapi/dependencies/utils.py` first.

**Call**

```bash
ls fastapi/dependencies/
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
__init__.py
models.py
utils.py
```

### 5. `run_command` · call 4 · swe_toolkit_coder

_+11.1 s · 3,579 in / 56 out_

**Thought**

> Let's see what's in `fastapi/dependencies/utils.py`.

**Call**

```bash
python3 .git/g4t/outline.py fastapi/dependencies/utils.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
def ensure_multipart_is_installed  97-121
def get_parameterless_sub_dependant  124-136
def get_flat_dependant  139-171
def _get_flat_fields_from_params  174-181
def get_flat_params  184-190
def get_typed_signature  193-207
def get_typed_annotation  210-216
def get_typed_return_annotation  219-228
def get_dependant  231-310
def add_non_field_param_to_dependency  313-334
class ParamDetails  338-341
def analyze_param  344-528
def add_param_to_fields  531-544
async def _solve_generator  547-555
class SolvedDependency  559-564
async def solve_dependencies  567-704
def _validate_value_with_model_field  707-722
def _get_multidict_value  725-746
def request_params_to_args  749-831
def is_union_of_base_models  834-850
def _should_embed_body_fields  853-874
async def _extract_form_body  877-921
async def request_body_to_args  924-971
def get_body_field  974-1037
OUTLINE: fastapi/dependencies/utils.py, 1038 lines, 24 definitions
```

### 6. `read_file` · call 5 · swe_toolkit_coder

_+13.3 s · 4,096 in / 61 out_

**Thought**

> `get_dependant` seems like a key function. Let's examine it.

**Call**

`filepath`: `"fastapi/dependencies/utils.py"`

`start_line`: `231`

`end_line`: `310`

**Result**

**ok** · `filepath`: "fastapi/dependencies/utils.py" · `start_line`: 231 · `end_line`: 310 · `total_lines`: 1037 · `is_truncated`: false

content:

```python
def get_dependant(
    *,
    path: str,
    call: Callable[..., Any],
    name: Optional[str] = None,
    own_oauth_scopes: Optional[List[str]] = None,
    parent_oauth_scopes: Optional[List[str]] = None,
    use_cache: bool = True,
    scope: Union[Literal["function", "request"], None] = None,
) -> Dependant:
    dependant = Dependant(
        call=call,
        name=name,
        path=path,
        use_cache=use_cache,
        scope=scope,
        own_oauth_scopes=own_oauth_scopes,
        parent_oauth_scopes=parent_oauth_scopes,
    )
    current_scopes = (parent_oauth_scopes or []) + (own_oauth_scopes or [])
    path_param_names = get_path_param_names(path)
    endpoint_signature = get_typed_signature(call)
    signature_params = endpoint_signature.parameters
    if isinstance(call, SecurityBase):
        security_requirement = SecurityRequirement(
            security_scheme=call, scopes=current_scopes
        )
        dependant.security_requirements.append(security_requirement)
    for param_name, param in signature_params.items():
        is_path_param = param_name in path_param_names
        param_details = analyze_param(
            param_name=param_name,
            annotation=param.annotation,
            value=param.default,
            is_path_param=is_path_param,
        )
        if param_details.depends is not None:
            assert param_details.depends.dependency
            if (
                (dependant.is_gen_callable or dependant.is_async_gen_callable)
                and dependant.computed_scope == "request"
                and param_details.depends.scope == "function"
            ):
                assert dependant.call
                raise DependencyScopeError(
                    f'The dependency "{dependant.call.__name__}" has a scope of '
                    '"request", it cannot depend on dependencies with scope "function".'
                )
            sub_own_oauth_scopes: List[str] = []
            if isinstance(param_details.depends, params.Security):
                if param_details.depends.scopes:
                    sub_own_oauth_scopes = list(param_details.depends.scopes)
            sub_dependant = get_dependant(
                path=path,
                call=param_details.depends.dependency,
                name=param_name,
                own_oauth_scopes=sub_own_oauth_scopes,
                parent_oauth_scopes=current_scopes,
                use_cache=param_details.depends.use_cache,
                scope=param_details.depends.scope,
            )
            dependant.dependencies.append(sub_dependant)
            continue
        if add_non_field_param_to_dependency(
            param_name=param_name,
            type_annotation=param_details.type_annotation,
            dependant=dependant,
        ):
            assert param_details.field is None, (
                f"Cannot specify multiple FastAPI annotations for {param_name!r}"
            )
            continue
        assert param_details.field is not None
        if isinstance(
            param_details.field.field_info, (params.Body, temp_pydantic_v1_params.Body)
        ):
            dependant.body_params.append(param_details.field)
        else:
            add_param_to_fields(field=param_details.field, dependant=dependant)
    return dependant
```

### 7. `read_file` · call 6 · swe_toolkit_coder

_+16.1 s · 5,113 in / 76 out_

**Thought**

> The `get_dependant` function uses `get_typed_signature(call)`. Let's see what `get_typed_signature` does.

**Call**

`end_line`: `207`

`filepath`: `"fastapi/dependencies/utils.py"`

`start_line`: `193`

**Result**

**ok** · `filepath`: "fastapi/dependencies/utils.py" · `start_line`: 193 · `end_line`: 207 · `total_lines`: 1037 · `is_truncated`: false

content:

```python
def get_typed_signature(call: Callable[..., Any]) -> inspect.Signature:
    signature = inspect.signature(call)
    unwrapped = inspect.unwrap(call)
    globalns = getattr(unwrapped, "__globals__", {})
    typed_params = [
        inspect.Parameter(
            name=param.name,
            kind=param.kind,
            default=param.default,
            annotation=get_typed_annotation(param.annotation, globalns),
        )
        for param in signature.parameters.values()
    ]
    typed_signature = inspect.Signature(typed_params)
    return typed_signature
```

### 8. `run_command` · call 7 · swe_toolkit_coder

_+19.0 s · 5,411 in / 99 out_

**Thought**

> `inspect.signature` should work with `functools.partial`.
> Wait, the issue says "partial of async and callable classes didn't work consistently".
>
> Let's see where `Dependant` is defined. It's probably in `fastapi/dependencies/models.py`.

**Call**

```bash
python3 .git/g4t/outline.py fastapi/dependencies/models.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
class SecurityRequirement  19-21
class Dependant  25-113
    def oauth_scopes  48-54
    def cache_key  57-65
    def _uses_scopes  68-76
    def _unwrapped_call  79-82
    def is_gen_callable  85-89
    def is_async_gen_callable  92-96
    def is_coroutine_callable  99-105
    def computed_scope  108-113
OUTLINE: fastapi/dependencies/models.py, 114 lines, 10 definitions
```

### 9. `read_file` · call 8 · swe_toolkit_coder

_+20.7 s · 5,710 in / 48 out_

**Thought**

> Let's look at `Dependant` class in `fastapi/dependencies/models.py`.

**Call**

`filepath`: `"fastapi/dependencies/models.py"`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `start_line`: 1 · `end_line`: 113 · `total_lines`: 113 · `is_truncated`: false

content:

```python
import inspect
import sys
from dataclasses import dataclass, field
from functools import cached_property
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
    scopes: Optional[Sequence[str]] = None


@dataclass
class Dependant:
    path_params: List[ModelField] = field(default_factory=list)
    query_params: List[ModelField] = field(default_factory=list)
    header_params: List[ModelField] = field(default_factory=list)
    cookie_params: List[ModelField] = field(default_factory=list)
    body_params: List[ModelField] = field(default_factory=list)
    dependencies: List["Dependant"] = field(default_factory=list)
    security_requirements: List[SecurityRequirement] = field(default_factory=list)
    name: Optional[str] = None
    call: Optional[Callable[..., Any]] = None
    request_param_name: Optional[str] = None
    websocket_param_name: Optional[str] = None
    http_connection_param_name: Optional[str] = None
    response_param_name: Optional[str] = None
    background_tasks_param_name: Optional[str] = None
    security_scopes_param_name: Optional[str] = None
    own_oauth_scopes: Optional[List[str]] = None
    parent_oauth_scopes: Optional[List[str]] = None
    use_cache: bool = True
    path: Optional[str] = None
    scope: Union[Literal["function", "request"], None] = None

    @cached_property
    def oauth_scopes(self) -> List[str]:
        scopes = self.parent_oauth_scopes.copy() if self.parent_oauth_scopes else []
        # This doesn't use a set to preserve order, just in case
        for scope in self.own_oauth_scopes or []:
            if scope not in scopes:
                scopes.append(scope)
        return scopes

    @cached_property
    def cache_key(self) -> DependencyCacheKey:
        scopes_for_cache = (
            tuple(sorted(set(self.oauth_scopes or []))) if self._uses_scopes else ()
        )
        return (
            self.call,
            scopes_for_cache,
            self.computed_scope or "",
        )

    @cached_property
    def _uses_scopes(self) -> bool:
        if self.own_oauth_scopes:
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
        return inspect.unwrap(self.call)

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

### 10. `run_command` · call 9 · swe_toolkit_coder

_+48.7 s · 7,069 in / 971 out_

**Thought**

> The issue is likely in `is_gen_callable`, `is_async_gen_callable`, and `is_coroutine_callable`.
> They all use `self._unwrapped_call`.
>
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:\n        if self.call is None:\n            return self.call  # pragma: no cover\n        return inspect.unwrap(self.call)
> ```
>
> `inspect.unwrap` unwraps decorators (functions wrapped by other functions).
> However, `functools.partial` objects are not "wrapped" in the sense that `inspect.unwrap` handles.
> `inspect.unwrap` follows the `__wrapped__` attribute. `functools.partial` objects do not have a `__wrapped__` attribute.
>
> If `self.call` is a `functools.partial` object, `inspect.unwrap(self.call)` will return the `partial` object itself.
>
> Then:
> `is_gen_callable`:
> ```python
>     @cached_property
>     def is_gen_callable(self) -> bool:
>         if inspect.isgeneratorfunction(self._unwrapped_call):
>             return True
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return inspect.isgeneratorfunction(dunder_call)
> ```
> If `self._unwrapped_call` is a `partial` object, `inspect.isgeneratorfunction` will be False.
> `dunder_call` will be the `__call__` method of the `partial` object, which is not a generator function.
>
> So for `functools.partial`, we need to look at the `func` attribute of the `partial` object.
>
> Wait, `functools.partial` objects can be nested. `partial(partial(func, a=1), b=2)`.
>
> We should probably recursively unwrap `partial` objects.
>
> Let's see how to handle `functools.partial`.
> A `partial` object has a `func` attribute which is the original callable.
>
> Let's try to create a reproduction test case.
> I'll create a file `repro.py` to test this.

**Call**

```bash
cat <<EOF > repro.py
import inspect
from functools import partial
from fastapi.dependencies.models import Dependant

def gen_func():
    yield 1

async def async_gen_func():
    yield 1

async def async_func():
    return 1

class CallableClass:
    async def __call__(self):
        return 1

def test_partial():
    # Plain function
    d1 = Dependant(call=gen_func)
    print(f"gen_func: is_gen={d1.is_gen_callable}")

    # Partial of plain function
    p1 = partial(gen_func)
    d2 = Dependant(call=p1)
    print(f"partial(gen_func): is_gen={d2.is_gen_callable}")

    # Partial of async gen function
    p2 = partial(async_gen_func)
    d3 = Dependant(call=p2)
    print(f"partial(async_gen_func): is_async_gen={d3.is_async_gen_callable}")

    # Partial of async function
    p3 = partial(async_func)
    d4 = Dependant(call=p3)
    print(f"partial(async_func): is_coroutine={d4.is_coroutine_callable}")

    # Partial of callable class
    cc = CallableClass()
    p4 = partial(cc)
    d5 = Dependant(call=p4)
    print(f"partial(CallableClass()): is_coroutine={d5.is_coroutine_callable}")

    # Nested partial
    p5 = partial(partial(gen_func))
    d6 = Dependant(call=p5)
    print(f"partial(partial(gen_func)): is_gen={d6.is_gen_callable}")

if __name__ == "__main__":
    test_partial()
EOF
python3 repro.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
gen_func: is_gen=True
partial(gen_func): is_gen=True
partial(async_gen_func): is_async_gen=True
partial(async_func): is_coroutine=False
partial(CallableClass()): is_coroutine=False
partial(partial(gen_func)): is_gen=True
```

### 11. `run_command` · call 10 · swe_toolkit_coder

_+61.6 s · 8,158 in / 425 out_

**Thought**

> Wait, `partial(gen_func)` worked! Why?
> Ah, let's look at `is_gen_callable` again.
>
> ```python
>     @cached_property
>     def is_gen_callable(self) -> bool:
>         if inspect.isgeneratorfunction(self._unwrapped_call):
>             return True
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return inspect.isgeneratorfunction(dunder_call)
> ```
>
> If `self._unwrapped_call` is a `partial` object, `inspect.isgeneratorfunction(self._unwrapped_call)` is False.
> Then it gets `dunder_call = getattr(self._unwrapped_call, "__call__", None)`.
> For a `partial` object, `__call__` is a method. Is it a generator function?
> Actually, `inspect.isgeneratorfunction` checks if the object is a generator function.
>
> Wait, I might have misread the output of `repro.py`.
> `gen_func: is_gen=True`
> `partial(gen_func): is_gen=True`
> `partial(async_gen_func): is_async_gen=True`
> `partial(async_func): is_coroutine=False`  <-- This should be True
> `partial(CallableClass()): is_coroutine=False` <-- This should be True
> `partial(partial(gen_func)): is_gen=True`
>
> Wait, why did `partial(gen_func)` work?
> Let's check `inspect.isgeneratorfunction(partial(gen_func))`.

**Call**

```bash
python3 -c "import inspect; from functools import partial; def g(): yield 1; print(inspect.isgeneratorfunction(partial(g)))"
```

**Result**

**error** · `error_type`: CommandError · `exit_code`: 1

error_message:

```text
  File "<string>", line 1
    import inspect; from functools import partial; def g(): yield 1; print(inspect.isgeneratorfunction(partial(g)))
                                                   ^^^
SyntaxError: invalid syntax
```

### 12. `run_command` · call 11 · swe_toolkit_coder

_+64.0 s · 8,747 in / 74 out_

**Thought**

> Ah, `def` cannot be used in a one-liner like that.

**Call**

```bash
python3 -c "import inspect; from functools import partial; 
def g(): 
    yield 1
print(inspect.isgeneratorfunction(partial(g)))"
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
True
```

### 13. `run_command` · call 12 · swe_toolkit_coder

_+65.8 s · 8,859 in / 52 out_

**Thought**

> Wait, `inspect.isgeneratorfunction(partial(g))` is True? That's surprising.
> Let me check the Python version.

**Call**

```bash
python3 --version
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
Python 3.12.13
```

### 14. `run_command` · call 13 · swe_toolkit_coder

_+68.5 s · 8,957 in / 93 out_

**Thought**

> In Python 3.12, `inspect.isgeneratorfunction` might be smarter.
>
> Let's check `iscoroutinefunction`.

**Call**

```bash
python3 -c "import inspect; from functools import partial; import asyncio; 
async def f(): 
    return 1
print(inspect.iscoroutinefunction(partial(f)))"
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
True
```

### 15. `run_command` · call 14 · swe_toolkit_coder

_+76.4 s · 9,088 in / 270 out_

**Thought**

> Wait, it's also True? Then why did my `repro.py` say `partial(async_func): is_coroutine=False`?
>
> Let's look at `is_coroutine_callable` in `fastapi/dependencies/models.py`:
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
> And `isroutine`:
> `inspect.isroutine(object)` returns True if the object is a user-defined or built-in function or method.
>
> Is a `partial` object a routine?

**Call**

```bash
python3 -c "import inspect; from functools import partial; def f(): pass; print(inspect.isroutine(partial(f)))"
```

**Result**

**error** · `error_type`: CommandError · `exit_code`: 1

error_message:

```text
  File "<string>", line 1
    import inspect; from functools import partial; def f(): pass; print(inspect.isroutine(partial(f)))
                                                   ^^^
SyntaxError: invalid syntax
```

### 16. `run_command` · call 15 · swe_toolkit_coder

_+78.4 s · 9,516 in / 58 out_

**Thought**

> Again with the one-liner.

**Call**

```bash
python3 -c "
import inspect
from functools import partial
def f(): pass
print(inspect.isroutine(partial(f)))
"
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
False
```

### 17. `run_command` · call 16 · swe_toolkit_coder

_+90.1 s · 9,613 in / 405 out_

**Thought**

> Aha! `inspect.isroutine(partial(f))` is False.
> So in `is_coroutine_callable`:
> 1. `inspect.isroutine(self._unwrapped_call)` is False.
> 2. `inspect.isclass(self._unwrapped_call)` is False.
> 3. `dunder_call = getattr(self._unwrapped_call, "__call__", None)`
> 4. `iscoroutinefunction(dunder_call)`
>
> For a `partial` object, `__call__` is a method. Is it a coroutine function?
> No, the `__call__` method of `functools.partial` is a regular function that calls the wrapped function.
>
> So `is_coroutine_callable` returns False for `partial(async_func)`.
>
> But `is_gen_callable` worked for `partial(gen_func)`. Why?
> ```python
>     @cached_property
>     def is_gen_callable(self) -> bool:
>         if inspect.isgeneratorfunction(self._unwrapped_call):
>             return True
>         dunder_call = getattr(self._unwrapped_call, "__call__", None)  # noqa: B004
>         return inspect.isgeneratorfunction(dunder_call)
> ```
> Wait, I just tested `inspect.isgeneratorfunction(partial(g))` and it was True!
> So `inspect.isgeneratorfunction` returns True for `partial` objects if the wrapped function is a generator function.
>
> Let's check `inspect.isasyncgenfunction`.

**Call**

```bash
python3 -c "
import inspect
from functools import partial
async def g(): 
    yield 1
print(inspect.isasyncgenfunction(partial(g)))
"
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
True
```

### 18. `run_command` · call 17 · swe_toolkit_coder

_+93.8 s · 10,056 in / 123 out_

**Thought**

> So `isgeneratorfunction` and `isasyncgenfunction` work with `partial` objects in Python 3.12.
> But `iscoroutinefunction` also worked in my test!
>
> Wait, let me re-test `iscoroutinefunction(partial(f))`.

**Call**

```bash
python3 -c "
import inspect
from functools import partial
import asyncio
async def f(): 
    return 1
print(inspect.iscoroutinefunction(partial(f)))
"
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
True
```

### 19. `run_command` · call 18 · swe_toolkit_coder

_+121.1 s · 10,217 in / 950 out_

**Thought**

> Yes, it is True.
> So why did `is_coroutine_callable` return False?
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
> Because `inspect.isroutine(partial(f))` is False!
> So it skips the first `if` and goes to the `dunder_call` part.
>
> So the fix is to make sure we handle `partial` objects by unwrapping them.
>
> We can use a helper function to recursively unwrap `partial` objects.
>
> ```python
> def unwrap_partial(call):
>     while hasattr(call, "func") and isinstance(call, partial):
>         call = call.func
>     return call
> ```
> Wait, `inspect.unwrap` already does some unwrapping, but not for `partial`.
>
> If we change `_unwrapped_call` to also unwrap `partial` objects, it might fix everything.
>
> Let's see:
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         
>         call = self.call
>         while hasattr(call, "func") and isinstance(call, partial):
>             call = call.func
>         return inspect.unwrap(call)
> ```
> Wait, `inspect.unwrap` should probably be called first, or in a loop.
> Actually, `partial` objects can be wrapped by decorators, and decorators can be wrapped by `partial`.
>
> The best way is probably:
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         
>         call = self.call
>         while True:
>             # Unwrap decorators
>             call = inspect.unwrap(call)
>             # Unwrap partials
>             if isinstance(call, partial):
>                 call = call.func
>             else:
>                 break
>         return call
> ```
> Wait, `inspect.unwrap` already loops.
>
> Let's try this:
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         
>         call = self.call
>         while True:
>             # Unwrap decorators
>             call = inspect.unwrap(call)
>             # Unwrap partials
>             if isinstance(call, partial):
>                 call = call.func
>             else:
>                 break
>         return call
> ```
> Wait, if I have `partial(decorated_func)`, `inspect.unwrap(partial)` returns `partial`. Then I unwrap `partial` to `decorated_func`. Then `inspect.unwrap(decorated_func)` returns the original function.
>
> Let's test this logic.

**Call**

```bash
cat <<EOF > test_unwrap.py
import inspect
from functools import partial

def decorator(f):
    def wrapper(*args, **kwargs):
        return f(*args, **kwargs)
    wrapper.__wrapped__ = f
    return wrapper

def func():
    return 1

decorated = decorator(func)
p1 = partial(decorated)
p2 = partial(p1)

def unwrap_all(call):
    while True:
        call = inspect.unwrap(call)
        if isinstance(call, partial):
            call = call.func
        else:
            break
    return call

print(f"Original: {func}")
print(f"Unwrapped: {unwrap_all(p2)}")
print(f"Success: {unwrap_all(p2) is func}")
EOF
python3 test_unwrap.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
Original: <function func at 0x7949feae2340>
Unwrapped: <function func at 0x7949feae2340>
Success: True
```

### 20. Text reply · swe_toolkit_coder

_+138.6 s · 11,250 in / 598 out_

> That looks correct.
>
> Now let's see if this fixes the `is_coroutine_callable` issue.
> If `self._unwrapped_call` is the original function, then `inspect.isroutine(self._unwrapped_call)` will be True, and `iscoroutinefunction(self._unwrapped_call)` will be True.
>
> What about `CallableClass`?
> ```python
> class CallableClass:
>     async def __call__(self):
>         return 1
> ```
> `cc = CallableClass()`
> `p = partial(cc)`
> `unwrap_all(p)` will return `cc`.
> `inspect.isroutine(cc)` is False.
> `inspect.isclass(cc)` is False.
> `dunder_call = getattr(cc, "__call__", None)`
> `iscoroutinefunction(dunder_call)` will be True.
>
> So it should work!
>
> Wait, I should check if `partial` is imported in `fastapi/dependencies/models.py`.
> It is not. I need to import it.
>
> Let's check the imports in `fastapi/dependencies/models.py`.
> ```python
> import inspect
> import sys
> from dataclasses import dataclass, field
> from functools import cached_property
> from typing import Any, Callable, List, Optional, Sequence, Union
> ```
> I need to add `from functools import cached_property, partial`.
>
> Let's apply the changes.
>
> Wait, I should also check if there are other places where `self.call` is used without unwrapping.
> In `Dependant.cache_key`:
> ```python
>     @cached_property
>     def cache_key(self) -> DependencyCacheKey:
>         scopes_for_cache = (
>             tuple(sorted(set(self.oauth_scopes or []))) if self._uses_scopes else ()
>         )
>         return (
>             self.call,
>             scopes_for_cache,
>             self.computed_scope or "",
>         )
> ```
> It uses `self.call`. If `self.call` is a `partial` object, the cache key will be different from the original function.
> Is this desired?
> Usually, `partial(func, a=1)` and `partial(func, a=2)` should have different cache keys.
> So using `self.call` here is correct.
>
> Now let's modify `fastapi/dependencies/models.py`.
>
> First, the import.

### 21. Final reply · swe_toolkit_coder

_+138.6 s_

> <|tool_call>call edit_file{filepath:<|"|>fastapi/dependencies/models.py<|"|>,new_string:<|"|>from functools import cached_property, partial<|"|>,old_string:<|"|>from functools import cached_property<|"|>}<tool_call|>

### 22. Text reply · harness

_+138.7 s_

> Your previous response reached the token limit before the tool call finished closing (<|tool_call|> was cut off). Do NOT repeat your prior reasoning in thought—emit your next tool call immediately, and if calling edit_file or write_file, split the change into smaller incremental edits.

### 23. `run_skill_script` · call 19 · toolkit_installer

_+139.5 s · 957 in / 31 out_

**Call**

`file_path`: `"scripts/install.py"`

`skill_name`: `"toolkit"`

**Result**

**success** · `skill_name`: "toolkit" · `file_path`: "scripts/install.py"

stdout:

```text
TOOLKIT READY in /tmp/swegemma_sandbox_377147a6-1ee_im7b4d49/workspace/.git/g4t: check.py, outline.py, finish.py
```

### 24. Final reply · toolkit_installer

_+139.9 s · 1,087 in / 6 out_

> done

### 25. `run_command` · call 20 · swe_toolkit_coder

_+180.1 s · 8,813 in / 1,289 out_

**Thought**

> The user wants to allow using `functools.partial()` with dependables in FastAPI.
> From my previous exploration:
> - `Dependant` class in `fastapi/dependencies/models.py` has properties `is_gen_callable`, `is_async_gen_callable`, and `is_coroutine_callable`.
> - These properties use `self._unwrapped_call`, which is `inspect.unwrap(self.call)`.
> - `inspect.unwrap` removes decorators that set `__wrapped__`, but it does NOT unwrap `functools.partial` objects.
> - In my `repro.py`, `partial(async_func)` resulted in `is_coroutine=False` and `partial(CallableClass())` resulted in `is_coroutine=False`.
> - `inspect.isroutine(partial(f))` is `False`.
> - `inspect.iscoroutinefunction(partial(f))` is `True` in Python 3.12 for functions, but maybe not for everything. Wait, my `repro.py` said `partial(async_func): is_coroutine=False`.
>
> Let's re-examine `is_coroutine_callable` in `fastapi/dependencies/models.py`:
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
> If `self._unwrapped_call` is a `partial` object:
> 1. `inspect.isroutine(partial_obj)` is `False`.
> 2. `inspect.isclass(partial_obj)` is `False`.
> 3. `dunder_call = getattr(partial_obj, "__call__", None)` is the `__call__` method of `partial`.
> 4. `iscoroutinefunction(partial_obj.__call__)` is `False` because `partial.__call__` is a regular function, not an async one.
>
> So, we need to unwrap `partial` objects as well.
>
> I should modify `_unwrapped_call` to also unwrap `partial` objects.
>
> Wait, `inspect.unwrap` only handles `__wrapped__`. `partial` objects have a `.func` attribute.
>
> Let's see how to properly unwrap both.
>
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         
>         call = self.call
>         while True:
>             if isinstance(call, partial):
>                 call = call.func
>             elif hasattr(call, "__wrapped__"):
>                 call = call.__wrapped__
>             else:
>                 break
>         return call
> ```
> Actually, `inspect.unwrap` does the `__wrapped__` part.
>
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         
>         call = self.call
>         while True:
>             call = inspect.unwrap(call)
>             if isinstance(call, partial):
>                 call = call.func
>             else:
>                 break
>         return call
> ```
> Wait, if I have `partial(decorated_func)`, `inspect.unwrap` won't work on `partial`. I need to check for `partial` first, then `unwrap`.
>
> ```python
>     @cached_property
>     def _unwrapped_call(self) -> Any:
>         if self.call is None:
>             return self.call  # pragma: no cover
>         
>         call = self.call
>         while True:
>             if isinstance(call, partial):
>                 call = call.func
>             else:
>                 unwrapped = inspect.unwrap(call)
>                 if unwrapped is call:
>                     break
>                 call = unwrapped
>         return call
> ```
>
> Let's test this logic with a script.

**Call**

```bash
cat <<EOF > test_unwrap_logic.py
import inspect
from functools import partial

def decorator(f):
    def wrapper(*args, **kwargs):
        return f(*args, **kwargs)
    wrapper.__wrapped__ = f
    return wrapper

def func():
    return 1

decorated = decorator(func)
p1 = partial(decorated)
p2 = partial(p1)

def unwrap_logic(call):
    while True:
        if isinstance(call, partial):
            call = call.func
        else:
            unwrapped = inspect.unwrap(call)
            if unwwrapped is call: # Typo here, fixing in next line
                break
            call = unwrapped
    return call

# Correcting the typo in the function
def unwrap_logic_fixed(call):
    while True:
        if isinstance(call, partial):
            call = call.func
        else:
            unwrapped = inspect.unwrap(call)
            if unwrapped is call:
                break
            call = unwrapped
    return call

print(f"Original: {func}")
print(f"Unwrapped: {unwrap_logic_fixed(p2)}")
print(f"Success: {unwrap_logic_fixed(p2) is func}")
EOF
python3 test_unwrap_logic.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
Original: <function func at 0x7990d0ea6200>
Unwrapped: <function func at 0x7990d0ea6200>
Success: True
```

> ⚠️ Budget: Only 9 tool call(s) remaining (20/29 used). Finalize your edits and call submit_patch soon.

### 26. `edit_file` · call 21 · swe_toolkit_coder

_+185.3 s · 10,224 in / 163 out_

**Thought**

> Now I will apply this change to `fastapi/dependencies/models.py`.
> I need to import `partial` from `functools` first. I already tried that but it was cut off.
>
> Wait, I should check if `partial` is already imported.
> Looking at `fastapi/dependencies/models.py` content from previous `read_file`:
> ```python
> from functools import cached_property
> ```
> It is not.
>
> Let's do the import and the change.

**Call**

`filepath`: `"fastapi/dependencies/models.py"`

`new_string`: `"from functools import cached_property, partial"`

`old_string`: `"from functools import cached_property"`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `occurrences`: 1 · `strategy`: "exact" · `is_truncated`: false

diff:

```diff
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -1,7 +1,7 @@
 import inspect
 import sys
 from dataclasses import dataclass, field
-from functools import cached_property
+from functools import cached_property, partial
 from typing import Any, Callable, List, Optional, Sequence, Union
 
 from fastapi._compat import ModelField
```

> ⚠️ Budget: Only 8 tool call(s) remaining (21/29 used). Finalize your edits and call submit_patch soon.

### 27. `edit_file` · call 22 · swe_toolkit_coder

_+191.5 s · 10,583 in / 209 out_

**Thought**

> Now I will modify `_unwrapped_call`.

**Call**

`filepath`: `"fastapi/dependencies/models.py"`

`new_string`:

```python
    @cached_property
    def _unwrapped_call(self) -> Any:
        if self.call is None:
            return self.call  # pragma: no cover
        call = self.call
        while True:
            if isinstance(call, partial):
                call = call.func
            else:
                unwrapped = inspect.unwrap(call)
                if unwwrapped is call:
                    break
                call = unwrapped
        return call
```

`old_string`:

```python
    @cached_property
    def _unwrapped_call(self) -> Any:
        if self.call is None:
            return self.call  # pragma: no cover
        return inspect.unwrap(self.call)
```

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `occurrences`: 1 · `strategy`: "exact" · `is_truncated`: false

diff:

```diff
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -79,7 +79,16 @@
     def _unwrapped_call(self) -> Any:
         if self.call is None:
             return self.call  # pragma: no cover
-        return inspect.unwrap(self.call)
+        call = self.call
+        while True:
+            if isinstance(call, partial):
+                call = call.func
+            else:
+                unwrapped = inspect.unwrap(call)
+                if unwwrapped is call:
+                    break
+                call = unwrapped
+        return call
 
     @cached_property
     def is_gen_callable(self) -> bool:
```

> ⚠️ Budget: Only 7 tool call(s) remaining (22/29 used). Finalize your edits and call submit_patch soon.

### 28. `edit_file` · call 23 · swe_toolkit_coder

_+194.5 s · 11,077 in / 88 out_

**Thought**

> Wait! I introduced a typo in the `edit_file` call: `unwwrapped` instead of `unwrapped`.
> I must fix it.

**Call**

`filepath`: `"fastapi/dependencies/models.py"`

`new_string`: `"                if unwrapped is call:"`

`old_string`: `"                if unwwrapped is call:"`

**Result**

**ok** · `filepath`: "fastapi/dependencies/models.py" · `occurrences`: 1 · `strategy`: "exact" · `is_truncated`: false

diff:

```diff
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -85,7 +85,7 @@
                 call = call.func
             else:
                 unwrapped = inspect.unwrap(call)
-                if unwwrapped is call:
+                if unwrapped is call:
                     break
                 call = unwrapped
         return call
```

> ⚠️ Budget: Only 6 tool call(s) remaining (23/29 used). Finalize your edits and call submit_patch soon.

### 29. `run_command` · call 24 · swe_toolkit_coder

_+208.7 s · 11,354 in / 489 out_

**Thought**

> Now I should run the `repro.py` again to verify the fix.

**Call**

```bash
cat <<EOF > repro.py
import inspect
from functools import partial
from fastapi.dependencies.models import Dependant

def gen_func():
    yield 1

async def async_gen_func():
    yield 1

async def async_func():
    return 1

class CallableClass:
    async def __call__(self):
        return 1

def test_partial():
    # Plain function
    d1 = Dependant(call=gen_func)
    print(f"gen_func: is_gen={d1.is_gen_callable}")

    # Partial of plain function
    p1 = partial(gen_func)
    d2 = Dependant(call=p1)
    print(f"partial(gen_func): is_gen={d2.is_gen_callable}")

    # Partial of async gen function
    p2 = partial(async_gen_func)
    d3 = Dependant(call=p2)
    print(f"partial(async_gen_func): is_async_gen={d3.is_async_gen_callable}")

    # Partial of async function
    p3 = partial(async_func)
    d4 = Dependant(call=p3)
    print(f"partial(async_func): is_coroutine={d4.is_coroutine_callable}")

    # Partial of callable class
    cc = CallableClass()
    p4 = partial(cc)
    d5 = Dependant(call=p4)
    print(f"partial(CallableClass()): is_coroutine={d5.is_coroutine_callable}")

    # Nested partial
    p5 = partial(partial(gen_func))
    d6 = Dependant(call=p5)
    print(f"partial(partial(gen_func)): is_gen={d6.is_gen_callable}")

if __name__ == "__main__":
    test_partial()
EOF
python3 repro.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
gen_func: is_gen=True
partial(gen_func): is_gen=True
partial(async_gen_func): is_async_gen=True
partial(async_func): is_coroutine=True
partial(CallableClass()): is_coroutine=True
partial(partial(gen_func)): is_gen=True
```

> ⚠️ Budget: Only 5 tool call(s) remaining (24/29 used). Finalize your edits and call submit_patch soon.

### 30. `run_command` · call 25 · swe_toolkit_coder

_+212.6 s · 11,996 in / 99 out_

**Thought**

> The `repro.py` now passes!
> `partial(async_func): is_coroutine=True`
> `partial(CallableClass()): is_coroutine=True`
>
> Now I should run `python3 .git/g4t/check.py` to make sure I didn't break anything.

**Call**

```bash
python3 .git/g4t/check.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
Changed: fastapi/dependencies/models.py, repro.py
Tests (tests/test_callable_endpoint.py), 3 s: 1 passed in 1.05s
CHECK PASS
```

> ⚠️ Budget: Only 4 tool call(s) remaining (25/29 used). Finalize your edits and call submit_patch soon.

### 31. `run_command` · call 26 · swe_toolkit_coder

_+219.3 s · 12,212 in / 51 out_

**Thought**

> Everything looks good. I'll run `finish.py` and then `submit_patch`.

**Call**

```bash
python3 .git/g4t/finish.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
Removed scratch files: repro.py
Changed source files: fastapi/dependencies/models.py
Test or config edits, which the grader discards: test_unwrap.py, test_unwrap_logic.py
 fastapi/dependencies/models.py | 13 +++++++++++--
 1 file changed, 11 insertions(+), 2 deletions(-)
FINISH: ready for submit_patch (compiles and imports)
```

> ⚠️ Budget: Only 3 tool call(s) remaining (26/29 used). Finalize your edits and call submit_patch soon.

### 32. `submit_patch` · free · swe_toolkit_coder

_+221.8 s · 12,430 in / 20 out_

**Thought**

> Now I submit the patch.

**Call**

_No arguments._

**Result**

**ok** · `patch_size`: 1041 · `files_changed`: 1

### 33. Text reply · swe_toolkit_coder

_+226.1 s · 12,487 in / 144 out_

> The task is complete.

### 34. Final reply · swe_toolkit_coder

_+226.1 s_

> The issue was that `functools.partial()` objects were not being properly unwrapped in `Dependant._unwrapped_call`, which caused `is_gen_callable`, `is_async_gen_callable`, and `is_coroutine_callable` to return incorrect results for partials of async functions and callable classes. I updated `_unwrapped_call` in `fastapi/dependencies/models.py` to recursively unwrap both `functools.partial` objects and decorated functions (using `inspect.unwrap`). This ensures that the underlying callable is correctly identified regardless of whether it's wrapped in `partial` or decorators.

## Grader

Resolved: **yes**, exit code 0.

<details><summary>Full test output</summary>

```text
STDOUT:
............                                                             [100%]
- generated xml file: /tmp/swegemma_sandbox_a83c93b7-095_jotgzyc7/tmp/_swegemma_junit_fdc1e97d5d8a.xml -
12 passed in 0.62s

STDERR:
```

</details>

## Submitted patch

```diff
diff --git a/fastapi/dependencies/models.py b/fastapi/dependencies/models.py
index 13486dd1..910c22da 100644
--- a/fastapi/dependencies/models.py
+++ b/fastapi/dependencies/models.py
@@ -1,7 +1,7 @@
 import inspect
 import sys
 from dataclasses import dataclass, field
-from functools import cached_property
+from functools import cached_property, partial
 from typing import Any, Callable, List, Optional, Sequence, Union
 
 from fastapi._compat import ModelField
@@ -79,7 +79,16 @@ class Dependant:
     def _unwrapped_call(self) -> Any:
         if self.call is None:
             return self.call  # pragma: no cover
-        return inspect.unwrap(self.call)
+        call = self.call
+        while True:
+            if isinstance(call, partial):
+                call = call.func
+            else:
+                unwrapped = inspect.unwrap(call)
+                if unwrapped is call:
+                    break
+                call = unwrapped
+        return call
 
     @cached_property
     def is_gen_callable(self) -> bool:
```
