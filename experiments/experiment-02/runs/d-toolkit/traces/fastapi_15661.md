# Arm D, 30 tasks: fastapi_15661

| | |
| :--- | :--- |
| Repository | fastapi/fastapi |
| Resolved | **no** |
| Stop reason | submitted |
| Counted tool calls | 20 |
| First source edit (call #) | 11 |
| Malformed calls | 1 |
| Compactions | 1 |
| Agent seconds | 305.2 |
| Hidden-test exit code | 2 |

## Task prompt

<details><summary>Show the full prompt</summary>

````text
You are evaluating a software engineering task for repository fastapi/fastapi.

Problem Statement:
👷 Automate release preparation

## Pull Request

👷 Automate release preparation

<!--
Please start with a GitHub Discussion.

Once a team member asks you to open a PR, create it and link the discussion here.

Obvious typo fixes can be made in a PR without starting a discussion.
-->

Discussion: <!-- Link to the GitHub Discussion -->

## Description

<!-- Write the description of your PR here -->

## AI Disclaimer

Codex with GPT-5.5, based on https://github.com/fastapi/asyncer/pull/608, reviewed by hand.

<!-- If using AI, write here the prompt and model used -->

<details>
<summary>AI transcript</summary>

<!-- Paste here the entire AI transcript -->

</details>

## Checklist

- [ ] This PR is an obvious typo fix, or it links to a GitHub Discussion for the proposed code change.
- [ ] I added tests for the change.
- [ ] The new or updated tests fail on the main branch and pass on this PR.
- [ ] Coverage stays at 100%.
- [ ] The documentation explains the change if needed.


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
./docs
./docs_src
./fastapi
./fastapi/.agents/skills
./fastapi/applications.py
./fastapi/background.py
./fastapi/cli.py
./fastapi/_compat
./fastapi/_compat/__init__.py
./fastapi/_compat/shared.py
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
./fastapi/sse.py
./fastapi/staticfiles.py
./fastapi/templating.py
./fastapi/testclient.py
./fastapi/types.py
./fastapi/utils.py
./fastapi/websockets.py
./LICENSE
./pyproject.toml
./pytest.ini
./README.md
./scripts
./scripts/add_latest_release_date.py
./scripts/contributors.py
./scripts/coverage.sh
./scripts/deploy_docs_status.py
./scripts/doc_parsing_utils.py
./scripts/docs.py
./scripts/format.sh
./scripts/general-llm-prompt.md
./scripts/label_approved.py
./scripts/lint.sh
./scripts/notify_translations.py
./scripts/people.py
./scripts/playwright
./scripts/playwright/cookie_param_models
./scripts/playwright/header_param_models
./scripts/playwright/json_base64_bytes
./scripts/playwright/query_param_models
./scripts/playwright/request_form_models
./scripts/playwright/separate_openapi_schemas
./scripts/playwright/sql_databases
./scripts/sponsors.py
./scripts/test-cov-html.sh
./scripts/test-cov.sh
./scripts/tests
./scripts/test.sh
./scripts/tests/test_translation_fixer
./scripts/topic_repos.py
./scripts/translate.py
./scripts/translation_fixer.py
./tests
./uv.lock
```
````

</details>

## Steps

### 1. `run_skill_script` · call 1 · toolkit_installer

_+1.8 s · 2,390 in / 31 out_

**Call**

`file_path`: `"scripts/install.py"`

`skill_name`: `"toolkit"`

**Result**

**success** · `skill_name`: "toolkit" · `file_path`: "scripts/install.py"

stdout:

```text
TOOLKIT READY in /tmp/swegemma_sandbox_18919cf9-9b7_3fikx09h/workspace/.git/g4t: check.py, outline.py, finish.py
```

### 2. Final reply · toolkit_installer

_+2.2 s · 2,519 in / 6 out_

> done

### 3. `run_command` · call 2 · swe_toolkit_coder

_+18.8 s · 3,358 in / 579 out_

**Thought**

> The user wants me to "Automate release preparation".
> Looking at the problem statement, it's a Pull Request description. It mentions "Automate release preparation" and refers to `https://github.com/fastapi/asyncer/pull/608`.
> Since I don't have access to the internet, I cannot check that PR.
> However, the task is to "Automate release preparation".
> Looking at the file structure, there are several scripts in `scripts/`.
> Maybe there's a new script to be added or an existing one to be modified.
> Wait, the problem statement is just a PR description. It doesn't explicitly say what to change in the code.
> Usually, "Automate release preparation" in the context of FastAPI might involve updating version numbers, changelogs, or some other release-related tasks.
>
> Let's look at the `scripts/` directory again.
> `scripts/add_latest_release_date.py`
> `scripts/contributors.py`
> `scripts/coverage.sh`
> `scripts/deploy_docs_status.py`
> `scripts/doc_parsing_utils.py`
> `scripts/docs.py`
> `scripts/format.sh`
> `scripts/general-llm-prompt.md`
> `scripts/label_approved.py`
> `scripts/lint.sh`
> `scripts/notify_translations.py`
> `scripts/people.py`
> `scripts/playwright`
> `scripts/sponsors.py`
> `scripts/test-cov-html.sh`
> `scripts/test-cov.sh`
> `scripts/test.sh`
> `scripts/tests`
> `scripts/topic_repos.py`
> `scripts/translate.py`
> `scripts/translation_fixer.py`
>
> The PR description says "Codex with GPT-5.5, based on https://github.com/fastapi/asyncer/pull/608, reviewed by hand."
> This suggests that the changes were already made in the PR, but I am supposed to implement them here? Or maybe the PR is what I'm supposed to implement?
> Wait, if I'm an agent tasked to fix an issue, and the issue is a PR description, it means I should implement the changes described in that PR.
> But the PR description is very sparse. It only says "Automate release preparation".
>
> Let's search for "release" in the codebase to see how releases are currently handled.

**Call**

```bash
grep -r "release" . | grep ".py" | head -n 20
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
./scripts/add_latest_release_date.py:"""Check release-notes.md and add today's date to the latest release header if missing."""
./scripts/add_latest_release_date.py:RELEASE_NOTES_FILE = "docs/en/docs/release-notes.md"
./scripts/add_latest_release_date.py:            print(f"Latest release {version} already has a date: {date_part}")
./scripts/add_latest_release_date.py:    print("No release header found")
./scripts/docs.py:    "release-notes.md",
./scripts/translation_fixer.py:    "release-notes.md",
./scripts/translate.py:    "release-notes.md",
./.pre-commit-config.yaml:        entry: uv run python scripts/add_latest_release_date.py
./docs/en/docs/release-notes.md:The focus of this release is **compatibility** with Pydantic v1 and v2, to make sure your current apps keep working. Later there will be more focus on refactors, correctness, code improvements, and then **performance** improvements. Some third-party early beta testers that ran benchmarks on the beta releases of FastAPI reported improvements of **2x - 3x**. Which is not bad for just doing `pip install --upgrade fastapi pydantic`. This was not an official benchmark and I didn't check it myself, but it's a good sign.
./docs/en/docs/release-notes.md:Python 3.6 reached the [end-of-life and is no longer supported by Python](https://www.python.org/downloads/release/python-3615/) since around a year ago.
./docs/en/docs/release-notes.md:Python 3.6 reached the [end-of-life and is no longer supported by Python](https://www.python.org/downloads/release/python-3615/) since around a year ago.
./docs_src/events/tutorial003_py310.py:    # Clean up the ML models and release the resources
./pyproject.toml:Changelog = "https://fastapi.tiangolo.com/release-notes/"
./pyproject.toml:    "docs/en/docs/release-notes.md",
```

stderr:

```text
grep: ./.git/objects/pack/pack-e4d223b87930ed921259b251cda0503cf60e10bf.pack: binary file matches
grep: ./.git/index: binary file matches
```

### 4. `read_file` · call 3 · swe_toolkit_coder

_+23.3 s · 4,589 in / 146 out_

**Thought**

> The PR description mentions `asyncer/pull/608`. Let's see if I can find any clues about what that PR did. Since I can't access the internet, I have to guess or look for similar patterns in the current repo.
> Wait, if the task is "Automate release preparation", and it's based on another PR in another repo, maybe it's about adding a script or modifying an existing one to automate some steps.
>
> Let's look at `scripts/add_latest_release_date.py`.

**Call**

`filepath`: `"scripts/add_latest_release_date.py"`

**Result**

**ok** · `filepath`: "scripts/add_latest_release_date.py" · `start_line`: 1 · `end_line`: 40 · `total_lines`: 40 · `is_truncated`: false

content:

```python
"""Check release-notes.md and add today's date to the latest release header if missing."""

import re
import sys
from datetime import date

RELEASE_NOTES_FILE = "docs/en/docs/release-notes.md"
RELEASE_HEADER_PATTERN = re.compile(r"^## (\d+\.\d+\.\d+)\s*(\(.*\))?\s*$")


def main() -> None:
    with open(RELEASE_NOTES_FILE) as f:
        lines = f.readlines()

    for i, line in enumerate(lines):
        match = RELEASE_HEADER_PATTERN.match(line)
        if not match:
            continue

        version = match.group(1)
        date_part = match.group(2)

        if date_part:
            print(f"Latest release {version} already has a date: {date_part}")
            sys.exit(0)

        today = date.today().isoformat()
        lines[i] = f"## {version} ({today})\n"
        print(f"Added date: {version} ({today})")

        with open(RELEASE_NOTES_FILE, "w") as f:
            f.writelines(lines)
        sys.exit(0)

    print("No release header found")
    sys.exit(1)


if __name__ == "__main__":
    main()
```

### 5. `read_file` · call 4 · swe_toolkit_coder

_+25.9 s · 5,168 in / 82 out_

**Thought**

> This script just adds the date to the latest release header in `release-notes.md`.
>
> The PR description says "Automate release preparation".
> Maybe it's about automating the version bump in `pyproject.toml`?
> Let's check `pyproject.toml`.

**Call**

`filepath`: `"pyproject.toml"`

**Result**

**ok** · `filepath`: "pyproject.toml" · `start_line`: 1 · `end_line`: 150 · `total_lines`: 352 · `is_truncated`: true

content:

```toml
[build-system]
requires = ["pdm-backend"]
build-backend = "pdm.backend"

[project]
name = "fastapi"
dynamic = ["version"]
description = "FastAPI framework, high performance, easy to learn, fast to code, ready for production"
readme = "README.md"
license = "MIT"
license-files = ["LICENSE"]
requires-python = ">=3.10"
authors = [
    { name = "Sebastián Ramírez", email = "tiangolo@gmail.com" },
]
classifiers = [
    "Intended Audience :: Information Technology",
    "Intended Audience :: System Administrators",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python",
    "Topic :: Internet",
    "Topic :: Software Development :: Libraries :: Application Frameworks",
    "Topic :: Software Development :: Libraries :: Python Modules",
    "Topic :: Software Development :: Libraries",
    "Topic :: Software Development",
    "Typing :: Typed",
    "Development Status :: 4 - Beta",
    "Environment :: Web Environment",
    "Framework :: AsyncIO",
    "Framework :: FastAPI",
    "Framework :: Pydantic",
    "Framework :: Pydantic :: 2",
    "Intended Audience :: Developers",
    "Programming Language :: Python :: 3 :: Only",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
    "Topic :: Internet :: WWW/HTTP :: HTTP Servers",
    "Topic :: Internet :: WWW/HTTP",
]
dependencies = [
    "starlette>=0.46.0",
    "pydantic>=2.9.0",
    "typing-extensions>=4.8.0",
    "typing-inspection>=0.4.2",
    "annotated-doc>=0.0.2",
]

[project.urls]
Homepage = "https://github.com/fastapi/fastapi"
Documentation = "https://fastapi.tiangolo.com/"
Repository = "https://github.com/fastapi/fastapi"
Issues = "https://github.com/fastapi/fastapi/issues"
Changelog = "https://fastapi.tiangolo.com/release-notes/"

[project.optional-dependencies]
standard = [
    "fastapi-cli[standard] >=0.0.8",
    "fastar >= 0.9.0",
    # For the test client
    "httpx >=0.23.0,<1.0.0",
    # For templates
    "jinja2 >=3.1.5",
    # For forms and file uploads
    "python-multipart >=0.0.18",
    # To validate email fields
    "email-validator >=2.0.0",
    # Uvicorn with uvloop
    "uvicorn[standard] >=0.12.0",
    # # Settings management
    "pydantic-settings >=2.0.0",
    # # Extra Pydantic data types
    "pydantic-extra-types >=2.0.0",
]

standard-no-fastapi-cloud-cli = [
    "fastapi-cli[standard-no-fastapi-cloud-cli] >=0.0.8",
    # For the test client
    "httpx >=0.23.0,<1.0.0",
    # For templates
    "jinja2 >=3.1.5",
    # For forms and file uploads
    "python-multipart >=0.0.18",
    # To validate email fields
    "email-validator >=2.0.0",
    # Uvicorn with uvloop
    "uvicorn[standard] >=0.12.0",
    # # Settings management
    "pydantic-settings >=2.0.0",
    # # Extra Pydantic data types
    "pydantic-extra-types >=2.0.0",
]

all = [
    "fastapi-cli[standard] >=0.0.8",
    # # For the test client
    "httpx >=0.23.0,<1.0.0",
    # For templates
    "jinja2 >=3.1.5",
    # For forms and file uploads
    "python-multipart >=0.0.18",
    # For Starlette's SessionMiddleware, not commonly used with FastAPI
    "itsdangerous >=1.1.0",
    # For Starlette's schema generation, would not be used with FastAPI
    "pyyaml >=5.3.1",
    # To validate email fields
    "email-validator >=2.0.0",
    # Uvicorn with uvloop
    "uvicorn[standard] >=0.12.0",
    # Settings management
    "pydantic-settings >=2.0.0",
    # Extra Pydantic data types
    "pydantic-extra-types >=2.0.0",
]

[project.scripts]
fastapi = "fastapi.cli:main"

[dependency-groups]
dev = [
    { include-group = "tests" },
    { include-group = "docs" },
    { include-group = "translations" },
    "playwright >=1.57.0",
    "prek >=0.2.22",
    "zizmor >=1.23.1",
]
docs = [
    { include-group = "docs-tests" },
    "black >=25.1.0",
    "cairosvg >=2.8.2",
    "griffe-typingdoc >=0.3.0",
    "griffe-warnings-deprecated >=1.1.0",
    "jieba >=0.42.1",
    "markdown-include-variants >=0.0.8",
    "mdx-include >=1.4.1,<2.0.0",
    "mkdocstrings[python] >=1.0.3",
    "pillow >=11.3.0",
    "python-slugify >=8.0.4",
    "pyyaml >=5.3.1,<7.0.0",
    "typer >=0.21.1",
    "zensical >=0.0.42",
]
docs-tests = [
    "httpx >=0.23.0,<1.0.0",
    "httpx2>=2.0.0",
    "ruff >=0.14.14",
```

### 6. `read_file` · call 5 · swe_toolkit_coder

_+29.5 s · 7,020 in / 83 out_

**Thought**

> In `pyproject.toml`, `version` is marked as `dynamic`.
>
> ```toml
> [project]
> name = "fastapi"
> dynamic = ["version"]
> ```
>
> This means the version is probably defined elsewhere, maybe in `fastapi/__init__.py`.

**Call**

`filepath`: `"fastapi/__init__.py"`

**Result**

**ok** · `filepath`: "fastapi/__init__.py" · `start_line`: 1 · `end_line`: 25 · `total_lines`: 25 · `is_truncated`: false

content:

```python
"""FastAPI framework, high performance, easy to learn, fast to code, ready for production"""

__version__ = "0.136.3"

from starlette import status as status

from .applications import FastAPI as FastAPI
from .background import BackgroundTasks as BackgroundTasks
from .datastructures import UploadFile as UploadFile
from .exceptions import HTTPException as HTTPException
from .exceptions import WebSocketException as WebSocketException
from .param_functions import Body as Body
from .param_functions import Cookie as Cookie
from .param_functions import Depends as Depends
from .param_functions import File as File
from .param_functions import Form as Form
from .param_functions import Header as Header
from .param_functions import Path as Path
from .param_functions import Query as Query
from .param_functions import Security as Security
from .requests import Request as Request
from .responses import Response as Response
from .routing import APIRouter as APIRouter
from .websockets import WebSocket as WebSocket
from .websockets import WebSocketDisconnect as WebSocketDisconnect
```

### 7. `read_file` · call 6 · swe_toolkit_coder

_+38.7 s · 7,425 in / 319 out_

**Thought**

> Yes, `__version__ = "0.136.3"` is in `fastapi/__init__.py`.
>
> Now, let's think about what "Automate release preparation" means.
> If I look at `asyncer/pull/608` (which I can't), but I can imagine what it does.
> Usually, it's a script that:
> 1. Takes a new version as input.
> 2. Updates `__version__` in `fastapi/__init__.py`.
> 3. Updates the release notes header in `docs/en/docs/release-notes.md`.
>
> Wait, `scripts/add_latest_release_date.py` already handles the date part of the release notes.
> Maybe the automation is about updating the version number in both places.
>
> Let's see if there are any other scripts that might be related.
> I saw `scripts/add_latest_release_date.py`.
>
> If I were to automate release preparation, I would create a script that:
> 1. Updates `fastapi/__init__.py` version.
> 2. Updates `docs/en/docs/release-notes.md` header.
>
> Let's see how `docs/en/docs/release-notes.md` looks.

**Call**

`filepath`: `"docs/en/docs/release-notes.md"`

`start_line`: `1`

`end_line`: `50`

**Result**

**ok** · `filepath`: "docs/en/docs/release-notes.md" · `start_line`: 1 · `end_line`: 50 · `total_lines`: 6929 · `is_truncated`: false

content:

```markdown
---
hide:
  - navigation
---

# Release Notes

## Latest Changes

### Docs

* ✏️ Use `Annotated` in inline example in `docs/en/docs/tutorial/body-multiple-params.md`. PR [#15591](https://github.com/fastapi/fastapi/pull/15591) by [@TheArchons](https://github.com/TheArchons).
* 📝 Remove "NGINX Unit" from the list of ASGI-servers in docs. PR [#15475](https://github.com/fastapi/fastapi/pull/15475) by [@angryfoxx](https://github.com/angryfoxx).
* 📝 Update `docs/en/docs/tutorial/security/oauth2-jwt.md`. PR [#14781](https://github.com/fastapi/fastapi/pull/14781) by [@zadevhub](https://github.com/zadevhub).

### Internal

* 🔥 Remove slim package stub, deprecated for a while. PR [#15649](https://github.com/fastapi/fastapi/pull/15649) by [@tiangolo](https://github.com/tiangolo).
* ⬆ Bump authlib from 1.6.11 to 1.7.2. PR [#15512](https://github.com/fastapi/fastapi/pull/15512) by [@dependabot[bot]](https://github.com/apps/dependabot).
* ⬆ Bump pymdown-extensions from 10.21.2 to 10.21.3. PR [#15569](https://github.com/fastapi/fastapi/pull/15569) by [@dependabot[bot]](https://github.com/apps/dependabot).
* ⬆ Bump CodSpeedHQ/action from 4.14.0 to 4.15.1. PR [#15513](https://github.com/fastapi/fastapi/pull/15513) by [@dependabot[bot]](https://github.com/apps/dependabot).
* ⬆ Bump python-multipart from 0.0.26 to 0.0.29. PR [#15595](https://github.com/fastapi/fastapi/pull/15595) by [@dependabot[bot]](https://github.com/apps/dependabot).
* 🔒️ Improve GitHub actions security. PR [#15607](https://github.com/fastapi/fastapi/pull/15607) by [@YuriiMotov](https://github.com/YuriiMotov).
* ⚰️ Remove ruff and coverage ignores for non-existing files. PR [#15610](https://github.com/fastapi/fastapi/pull/15610) by [@YuriiMotov](https://github.com/YuriiMotov).
* ✅ Use custom `changing_dir` instead of `CLIRunner.isolated_filesystem` to set working dir. PR [#15616](https://github.com/fastapi/fastapi/pull/15616) by [@YuriiMotov](https://github.com/YuriiMotov).
* ✅ Add `httpx2` test dependency to avoid deprecation warning. PR [#15603](https://github.com/fastapi/fastapi/pull/15603) by [@YuriiMotov](https://github.com/YuriiMotov).
* ⬆ Bump the python-packages group with 15 updates. PR [#15594](https://github.com/fastapi/fastapi/pull/15594) by [@dependabot[bot]](https://github.com/apps/dependabot).
* 👷 Configure Dependabot to group updates and update weekly. PR [#15560](https://github.com/fastapi/fastapi/pull/15560) by [@YuriiMotov](https://github.com/YuriiMotov).

## 0.136.3 (2026-05-23)

### Refactors

* ♻️ Do not accept underscore headers when using `convert_underscores=True` (the default). PR [#15589](https://github.com/fastapi/fastapi/pull/15589) by [@tiangolo](https://github.com/tiangolo).

## 0.136.2 (2026-05-23)

### Refactors

* ♻️ Validate Server Sent Event fields to avoid applications from sending broken data. PR [#15588](https://github.com/fastapi/fastapi/pull/15588) by [@tiangolo](https://github.com/tiangolo).

### Docs

* 📝 Document `--entrypoint` CLI option. PR [#15464](https://github.com/fastapi/fastapi/pull/15464) by [@YuriiMotov](https://github.com/YuriiMotov).
* 📝 Update and simplify docs about help and management. PR [#15583](https://github.com/fastapi/fastapi/pull/15583) by [@tiangolo](https://github.com/tiangolo).
* 📝 Add docs references to central contributing docs. PR [#15580](https://github.com/fastapi/fastapi/pull/15580) by [@tiangolo](https://github.com/tiangolo).
* 📝 Update security policy. PR [#15577](https://github.com/fastapi/fastapi/pull/15577) by [@tiangolo](https://github.com/tiangolo).
* 🍱 Update sponsors: TalorData image. PR [#15562](https://github.com/fastapi/fastapi/pull/15562) by [@tiangolo](https://github.com/tiangolo).
* 📝 Update docs, simplify usage of admonitions, only default ones. PR [#15553](https://github.com/fastapi/fastapi/pull/15553) by [@tiangolo](https://github.com/tiangolo).
* 📝 Fix image URLs in `index.md`. PR [#15534](https://github.com/fastapi/fastapi/pull/15534) by [@YuriiMotov](https://github.com/YuriiMotov).
```

### 8. `run_command` · call 7 · swe_toolkit_coder

_+54.2 s · 9,384 in / 503 out_

**Thought**

> The release notes have headers like `## 0.136.3 (2026-05-23)`.
>
> If I want to automate release preparation, I should probably create a script that:
> 1. Updates `fastapi/__init__.py`'s `__version__`.
> 2. Adds a new header `## <version>` to `docs/en/docs/release-notes.md`.
>
> Wait, `scripts/add_latest_release_date.py` already does the date part.
> Maybe the "Automate release preparation" is about combining these into one script or adding the version update part.
>
> Let's look at the `asyncer` PR 608 if I can find any clues. I can't.
> But let's see if there are any other scripts in `scripts/` that I missed.
> I've seen:
> `scripts/add_latest_release_date.py`
> `scripts/contributors.py`
> `scripts/coverage.sh`
> `scripts/deploy_docs_status.py`
> `scripts/doc_parsing_utils.py`
> `scripts/docs.py`
> `scripts/format.sh`
> `scripts/general-llm-prompt.md`
> `scripts/label_approved.py`
> `scripts/lint.sh`
> `scripts/notify_translations.py`
> `scripts/people.py`
> `scripts/playwright`
> `scripts/sponsors.py`
> `scripts/test-cov-html.sh`
> `scripts/test-cov.sh`
> `scripts/test.sh`
> `scripts/tests`
> `scripts/topic_repos.py`
> `scripts/translate.py`
> `scripts/translation_fixer.py`
>
> None of these seem to be a general "release preparation" script.
>
> Wait, if the task is "Automate release preparation", maybe it's about creating a new script `scripts/release.py`?
>
> Let's try to find if there's any mention of "release" in other files.

**Call**

```bash
grep -r "release" . | grep ".py" | grep -v "scripts/" | head -n 20
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
./docs/en/docs/release-notes.md:The focus of this release is **compatibility** with Pydantic v1 and v2, to make sure your current apps keep working. Later there will be more focus on refactors, correctness, code improvements, and then **performance** improvements. Some third-party early beta testers that ran benchmarks on the beta releases of FastAPI reported improvements of **2x - 3x**. Which is not bad for just doing `pip install --upgrade fastapi pydantic`. This was not an official benchmark and I didn't check it myself, but it's a good sign.
./docs/en/docs/release-notes.md:Python 3.6 reached the [end-of-life and is no longer supported by Python](https://www.python.org/downloads/release/python-3615/) since around a year ago.
./docs/en/docs/release-notes.md:Python 3.6 reached the [end-of-life and is no longer supported by Python](https://www.python.org/downloads/release/python-3615/) since around a year ago.
./docs_src/events/tutorial003_py310.py:    # Clean up the ML models and release the resources
./pyproject.toml:Changelog = "https://fastapi.tiangolo.com/release-notes/"
./pyproject.toml:    "docs/en/docs/release-notes.md",
```

stderr:

```text
grep: ./.git/objects/pack/pack-e4d223b87930ed921259b251cda0503cf60e10bf.pack: binary file matches
grep: ./.git/index: binary file matches
```

### 9. `run_command` · call 8 · swe_toolkit_coder

_+113.8 s · 10,323 in / 2,071 out_

**Thought**

> Okay, so it seems there is no existing release script.
>
> If I look at the PR description again:
> "Codex with GPT-5.5, based on https://github.com/fastapi/asyncer/pull/608, reviewed by hand."
>
> Since I cannot see the PR, I have to infer what "Automate release preparation" means.
> In many projects, this means a script that:
> 1. Updates the version in the source code.
> 2. Updates the version in the documentation.
> 3. Maybe creates a git tag or a github release (but that's usually done by CI).
>
> Let's assume the goal is to create a script that updates the version in `fastapi/__init__.py` and adds the version header to `docs/en/docs/release-notes.md`.
>
> Wait, if I look at `scripts/add_latest_release_date.py`, it already handles adding the date to the latest release header.
>
> ```python
> def main() -> None:
>     with open(RELEASE_NOTES_FILE) as f:
>         lines = f.readlines()
>
>     for i, line in enumerate(lines):
>         match = RELEASE_HEADER_PATTERN.match(line)
>         if not match:
>             continue
>
>         version = match.group(1)
>         date_part = match.group(2)
>
>         if date_part:
>             print(f"Latest release {version} already has a date: {date_part}")
>             sys.exit(0)
>
>         today = date.today().isoformat()
>         lines[i] = f"## {version} ({today})\n"
>         print(f"Added date: {version} ({today})")
>
>         with open(RELEASE_NOTES_FILE, "w") as f:
>             f.writelines(lines)
>         sys.exit(0)
> ```
>
> This script expects the version header to already exist, but without the date.
> So the process is:
> 1. Add `## <version>` to `release-notes.md`.
> 2. Update `__version__` in `fastapi/__init__.py`.
> 3. Run `scripts/add_latest_release_date.py` to add the date.
>
> Maybe the "Automate release preparation" is to combine these into one script.
>
> Let's try to find if there's any other clue.
> The PR description is very short.
>
> Wait, I just noticed that the PR description is actually the *entire* issue.
> "👷 Automate release preparation"
> And then it says "Codex with GPT-5.5, based on https://github.com/fastapi/asyncer/pull/608, reviewed by hand."
>
> If I can't see the PR, maybe I should look for what `asyncer` did in PR 608.
> Since I can't, I'll try to implement a script that does exactly what I thought: update version in `__init__.py` and add header in `release-notes.md`.
>
> But wait, if I'm supposed to "Automate release preparation", maybe I should look at how other FastAPI scripts are written.
>
> Let's see if there are any other scripts that modify files.
> `scripts/add_latest_release_date.py` modifies `docs/en/docs/release-notes.md`.
>
> Let's try to implement a script `scripts/release.py` that:
> 1. Takes a version as an argument.
> 2. Updates `fastapi/__init__.py`.
> 3. Updates `docs/en/docs/release-notes.md` by inserting `## <version>` at the top of the release notes (after "## Latest Changes" or similar).
>
> Wait, looking at `docs/en/docs/release-notes.md`:
> ```
> # Release Notes
>
> ## Latest Changes
>
> ### Docs
> ...
> ### Internal
> ...
>
> ## 0.136.3 (2026-05-23)
> ```
>
> The "Latest Changes" section seems to be for the *upcoming* release.
> When a release is made, the "Latest Changes" content should be moved under the new version header.
>
> So the "release preparation" should:
> 1. Create a new version header `## <version>`.
> 2. Move the content of "Latest Changes" under this new header.
> 3. Update `__version__` in `fastapi/__init__.py`.
>
> Let's refine this.
> The "Latest Changes" section starts at `## Latest Changes` and ends at the first `## \d+\.\d+\.\d+` header.
>
> Wait, if I look at `docs/en/docs/release-notes.md` again:
> ```
> # Release Notes
>
> ## Latest Changes
>
> ### Docs
>
> * ✏️ Use `Annotated` in inline example in `docs/en/docs/tutorial/body-multiple-params.md`. PR [#15591](https://github.com/fastapi/fastapi/pull/15591) by [@TheArchons](https://github.com/TheArchons).
> ...
> ### Internal
>
> * 🔥 Remove slim package stub, deprecated for a while. PR [#15649](https://github.com/fastapi/fastapi/pull/15649) by [@tiangolo](https://github.com/tiangolo).
> ...
>
> ## 0.136.3 (2026-05-23)
> ```
>
> So the "Latest Changes" section is everything between `## Latest Changes` and the first `## 0.136.3`.
>
> The automation should:
> 1. Take the new version (e.g., `0.136.4`).
> 2. In `docs/en/docs/release-notes.md`:
>     a. Find the content between `## Latest Changes` and the first `## \d+\.\d+\.\d+`.
>     b. Replace `## Latest Changes` with `## <version>`.
>     c. (Optional) Add the date, but `scripts/add_latest_release_date.py` already does that.
>     d. Re-insert `## Latest Changes` after the new version header's content? No, that doesn't make sense.
>     Actually, the "Latest Changes" section should be *reset* to be empty (just the header and maybe some subheaders) for the next release.
>
> Wait, if I look at the structure:
> `# Release Notes`
> `## Latest Changes`
> `<content for next release>`
> `## 0.136.3 (2026-05-23)`
> `<content for 0.136.3>`
>
> When releasing `0.136.4`:
> 1. The `<content for next release>` becomes the content for `0.136.4`.
> 2. We insert `## 0.136.4` before that content.
> 3. We keep `## Latest Changes` at the top, but empty.
>
> So:
> `# Release Notes`
> `## Latest Changes`
> (empty or just subheaders)
> `## 0.136.4`
> `<content for 0.136.4>`
> `## 0.136.3 (2026-05-23)`
>
> Let's check if this is how it works.
> If I look at the current file:
> `## Latest Changes` is followed by `### Docs` and `### Internal`.
> Then `## 0.136.3 (2026-05-23)`.
>
> So the "Latest Changes" section is the part that is currently being populated.
>
> The automation should:
> 1. Update `fastapi/__init__.py` version.
> 2. In `docs/en/docs/release-notes.md`:
>     a. Find the block from `## Latest Changes` to the first `## \d+\.\d+\.\d+`.
>     b. Extract the content after `## Latest Changes`.
>     c. Replace `## Latest Changes` with `## Latest Changes\n\n`.
>     d. Insert `## <version>\n\n<extracted content>` before the first `## \d+\.\d+\.\d+`.
>
> Wait, that's not quite right.
> If I have:
> ```
> ## Latest Changes
> ### Docs
> * item 1
> ### Internal
> * item 2
> ## 0.136.3
> ```
> And I release `0.136.4`:
> ```
> ## Latest Changes
>
> ## 0.136.4
> ### Docs
> * item 1
> ### Internal
> * item 2
> ## 0.136.3
> ```
> This looks correct.
>
> Now let's see how to implement this.
> I'll create `scripts/release.py`.
>
> But wait, I should check if there is any other way.
> Maybe I should look at `asyncer`'s PR 608 if I can find it in the current repo? No, it's a different repo.
>
> Let's try to see if there are any other files that might be relevant.

**Call**

```bash
find . -name "*release*"
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
./scripts/add_latest_release_date.py
./docs/en/docs/release-notes.md
```

### 10. `read_file` · call 9 · swe_toolkit_coder

_+116.6 s · 12,457 in / 90 out_

**Thought**

> Okay, so it's just those two.
>
> Let's implement `scripts/release.py`.
>
> Wait, I should check if I should use `typer` for the CLI, as it's used in `fastapi-cli`.
> Let's check `fastapi/cli.py`.

**Call**

`filepath`: `"fastapi/cli.py"`

**Result**

**ok** · `filepath`: "fastapi/cli.py" · `start_line`: 1 · `end_line`: 13 · `total_lines`: 13 · `is_truncated`: false

content:

```python
try:
    from fastapi_cli.cli import main as cli_main

except ImportError:  # pragma: no cover
    cli_main = None  # type: ignore


def main() -> None:
    if not cli_main:  # type: ignore[truthy-function]
        message = 'To use the fastapi command, please install "fastapi[standard]":\n\n\tpip install "fastapi[standard]"\n'
        print(message)
        raise RuntimeError(message)  # noqa: B904
    cli_main()
```

### 11. `run_command` · call 10 · swe_toolkit_coder

_+165.9 s · 12,753 in / 1,701 out_

**Thought**

> `fastapi/cli.py` just delegates to `fastapi_cli`.
>
> Let's look at other scripts in `scripts/` to see their style.
> `scripts/add_latest_release_date.py` is a simple script with a `main()` function.
>
> I'll implement `scripts/release.py` as a simple script.
>
> ```python
> import re
> import sys
> from pathlib import Path
>
> VERSION_FILE = Path("fastapi/__init__.py")
> RELEASE_NOTES_FILE = Path("docs/en/docs/release-notes.md")
>
> def update_version(version: str) -> None:
>     content = VERSION_FILE.read_text()
>     new_content = re.sub(r'__version__ = ".*"', f'__version__ = "{version}"', content)
>     VERSION_FILE.write_text(new_content)
>     print(f"Updated version to {version} in {VERSION_FILE}")
>
> def update_release_notes(version: str) -> None:
>     lines = RELEASE_NOTES_FILE.read_text().splitlines()
>     
>     # Find "## Latest Changes" and the first version header
>     latest_changes_idx = -1
>     first_version_idx = -1
>     
>     for i, line in enumerate(lines):
>         if line.strip() == "## Latest Changes":
>             latest_changes_idx = i
>         if first_version_idx == -1 and re.match(r"^## \d+\.\d+\.\d+", line.strip()):
>             first_version_idx = i
>             break
>             
>     if latest_changes_idx == -1:
>         print("Could not find '## Latest Changes' in release notes")
>         sys.exit(1)
>         
>     if first_version_idx == -1:
>         # If no previous version exists, we take everything after "## Latest Changes"
>         content_start = latest_changes_idx + 1
>         content_end = len(lines)
>     else:
>         content_start = latest_changes_idx + 1
>         content_end = first_version_idx
>         
>     # Extract content of "Latest Changes"
>     latest_changes_content = lines[content_start:content_end]
>     
>     # Remove empty lines at start and end of content
>     while latest_changes_content and not latest_changes_content[0].strip():
>         latest_changes_content.pop(0)
>     while latest_changes_content and not latest_changes_content[-1].strip():
>         latest_changes_content.pop()
>         
>     # Construct new lines
>     # 1. Keep everything up to "## Latest Changes"
>     new_lines = lines[:latest_changes_idx + 1]
>     # 2. Add a blank line after "## Latest Changes"
>     new_lines.append("")
>     # 3. Insert the new version header and its content
>     new_lines.append(f"## {version}")
>     new_lines.append("")
>     new_lines.extend(latest_changes_content)
>     new_lines.append("")
>     # 4. Add the rest of the file from the first version header onwards
>     if first_version_idx != -1:
>         new_lines.extend(lines[first_version_idx:])
>     
>     RELEASE_NOTES_FILE.write_text("\n".join(new_lines) + "\n")
>     print(f"Updated release notes for version {version}")
>
> def main():
>     if len(sys.argv) != 2:
>         print("Usage: python scripts/release.py <version>")
>         sys.exit(1)
>         
>     version = sys.argv[1]
>     update_version(version)
>     update_release_notes(version)
>
> if __name__ == "__main__":
>     main()
> ```
>
> Wait, I should check if `scripts/add_latest_release_date.py` should be called by this script.
> The PR description says "Automate release preparation".
> If I combine everything, it's more automated.
>
> Let's see if I can import `main` from `scripts.add_latest_release_date`.
>
> Actually, I can just call it using `subprocess` or just copy the logic.
> But the instructions say "Fix every place with the same logic".
>
> Let's refine the `update_release_notes` logic.
> If `latest_changes_content` is empty, should I still create a version header?
> Probably yes, but maybe only if there's something to release.
>
> Wait, if I look at `docs/en/docs/release-notes.md` again:
> ```
> ## Latest Changes
>
> ### Docs
>
> * ✏️ Use `Annotated` in inline example in `docs/en/docs/tutorial/body-multiple-params.md`. PR [#15591](https://github.com/fastapi/fastapi/pull/15591) by [@TheArchons](https://github.com/TheArchons).
> ...
> ### Internal
>
> * 🔥 Remove slim package stub, deprecated for a while. PR [#15649](https://github.com/fastapi/fastapi/pull/15649) by [@tiangolo](https://github.com/tiangolo).
> ...
>
> ## 0.136.3 (2026-05-23)
> ```
>
> If I use my proposed logic:
> `latest_changes_idx` is at `## Latest Changes`.
> `first_version_idx` is at `## 0.136.3 (2026-05-23)`.
> `latest_changes_content` will be everything from `### Docs` to the last item in `### Internal`.
>
> Then `new_lines` will be:
> `# Release Notes`
> `## Latest Changes`
> (blank line)
> `## 0.136.4`
> (blank line)
> `### Docs`
> `* item 1`
> ...
> `### Internal`
> `* item 2`
> (blank line)
> `## 0.136.3 (2026-05-23)`
>
> This looks correct.
>
> Now, what about the date?
> `scripts/add_latest_release_date.py` looks for `## \d+\.\d+\.\d+` and adds the date if it's missing.
> So if I run my script and then `scripts/add_latest_release_date.py`, it will add the date to `## 0.136.4`.
>
> So the full automation would be:
> 1. `python scripts/release.py 0.136.4`
> 2. `python scripts/add_latest_release_date.py`
>
> Maybe I should just put the call to `add_latest_release_date.py` inside `release.py`.
>
> Let's check if there are any other things to automate.
> The PR description is so vague. "Automate release preparation".
>
> Wait, I just realized that I might be overthinking. Maybe the task is just to implement the script that does these two things.
>
> Let's try to see if there are any other clues in the repository.
> I'll search for "release" in all files again, but more carefully.

**Call**

```bash
grep -r "release" . | grep -v ".git" | head -n 50
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
./scripts/add_latest_release_date.py:"""Check release-notes.md and add today's date to the latest release header if missing."""
./scripts/add_latest_release_date.py:RELEASE_NOTES_FILE = "docs/en/docs/release-notes.md"
./scripts/add_latest_release_date.py:            print(f"Latest release {version} already has a date: {date_part}")
./scripts/add_latest_release_date.py:    print("No release header found")
./scripts/docs.py:    "release-notes.md",
./scripts/translation_fixer.py:    "release-notes.md",
./scripts/translate.py:    "release-notes.md",
./.pre-commit-config.yaml:      - id: add-release-date
./.pre-commit-config.yaml:        name: add date to latest release header
./.pre-commit-config.yaml:        entry: uv run python scripts/add_latest_release_date.py
./.pre-commit-config.yaml:        files: ^docs/en/docs/release-notes\.md$
./README.md:"_**Netflix** is pleased to announce the open-source release of our **crisis management** orchestration framework: **Dispatch**! [built with **FastAPI**]_"
./README.md:There's a [FastAPI mini documentary](https://www.youtube.com/watch?v=mpR8ngthqiE) released at the end of 2025, you can watch it online:
./docs/tr/docs/deployment/versions.md:Mevcut sürümleri (ör. en güncel son sürümün hangisi olduğunu kontrol etmek için) [Sürüm Notları](../release-notes.md) sayfasında görebilirsiniz.
./docs/tr/docs/help-fastapi.md:Böylece **FastAPI**'nin bug fix'ler ve yeni özelliklerle gelen her yeni release'inde (yeni versiyonunda) email ile bildirim alırsınız.
./docs/ko/docs/deployment/versions.md:사용 가능한 버전(예: 현재 최신 버전이 무엇인지 확인하기 위해)은 [릴리스 노트](../release-notes.md)에서 확인할 수 있습니다.
./docs/zh-hant/docs/deployment/versions.md:你可以在 [發行說明](../release-notes.md) 查看可用版本（例如用來確認目前最新版本）。
./docs/fr/docs/deployment/versions.md:Vous pouvez consulter les versions disponibles (par exemple, pour vérifier quelle est la dernière version en date) dans les [Notes de version](../release-notes.md).
./docs/fr/docs/help-fastapi.md:Ainsi, vous recevrez des notifications (par e‑mail) chaque fois qu'il y aura une nouvelle release (une nouvelle version) de **FastAPI** avec des corrections de bugs et de nouvelles fonctionnalités.
./docs/ja/docs/deployment/versions.md:利用可能なバージョン（例: 現在の最新が何かを確認するため）は、[Release Notes](../release-notes.md) で確認できます。
./docs/es/docs/deployment/versions.md:Puedes ver las versiones disponibles (por ejemplo, para revisar cuál es la más reciente) en las [Release Notes](../release-notes.md).
./docs/de/docs/deployment/versions.md:Die verfügbaren Versionen können Sie in den [Versionshinweisen](../release-notes.md) einsehen (z. B. um zu überprüfen, welches die neueste Version ist).
./docs/zh/docs/deployment/versions.md:你可以在[发行说明](../release-notes.md)中查看可用版本（例如查看当前最新版本）。
./docs/en/mkdocs.yml:- release-notes.md
./docs/en/docs/deployment/versions.md:You can see the available versions (e.g. to check what is the current latest) in the [Release Notes](../release-notes.md).
./docs/en/docs/advanced/events.md:And then, right after the `yield`, we unload the model. This code will be executed **after** the application **finishes handling requests**, right before the *shutdown*. This could, for example, release resources like memory or a GPU.
./docs/en/docs/advanced/events.md:There's a high chance that the logic for your *startup* and *shutdown* is connected, you might want to start something and then finish it, acquire a resource and then release it, etc.
./docs/en/docs/advanced/advanced-dependencies.md:That way the session would release the database connection, so other requests could use it.
./docs/en/docs/help-fastapi.md:By doing it, you will receive notifications (in your email) whenever there's a new release (a new version) of **FastAPI** with bug fixes and new features.
./docs/en/docs/release-notes.md:There are no major nor breaking changes in this release. ☕️
./docs/en/docs/release-notes.md:This release is mainly a big internal refactor to enable adding support for Pydantic models for `Form` fields, but that feature comes in the next release.
./docs/en/docs/release-notes.md:This release shouldn't affect apps using FastAPI in any way. You don't even have to upgrade to this version yet. It's just a checkpoint. 🤓
./docs/en/docs/release-notes.md:This release is mainly internal refactors, it shouldn't affect apps using FastAPI in any way. You don't even have to upgrade to this version yet. There are a few bigger releases coming right after. 🚀
./docs/en/docs/release-notes.md:The focus of this release is **compatibility** with Pydantic v1 and v2, to make sure your current apps keep working. Later there will be more focus on refactors, correctness, code improvements, and then **performance** improvements. Some third-party early beta testers that ran benchmarks on the beta releases of FastAPI reported improvements of **2x - 3x**. Which is not bad for just doing `pip install --upgrade fastapi pydantic`. This was not an official benchmark and I didn't check it myself, but it's a good sign.
./docs/en/docs/release
```

stderr:

```text
grep: ./.git/objects/pack/pack-e4d223b87930ed921259b251cda0503cf60e10bf.pack: binary file matches
grep: ./.git/index: binary file matches
```

### 12. `write_file` · call 11 · swe_toolkit_coder

_+195.5 s · 16,012 in / 959 out_

**Thought**

> I don't see any other release-related scripts.
>
> Let's implement `scripts/release.py` as I planned.
> I'll make it a bit more robust.
>
> Wait, I should check if I should use `uv run python scripts/release.py` as seen in `.pre-commit-config.yaml`.
>
> Let's write the script.

**Call**

`content`:

```python
\"\"\"Automate release preparation by updating version in __init__.py and release-notes.md.\"\"\"

import re
import sys
from pathlib import Path

VERSION_FILE = Path(\"fastapi/__init__.py\")
RELEASE_NOTES_FILE = Path(\"docs/en/docs/release-notes.md\")

def update_version(version: str) -> None:
    content = VERSION_FILE.read_text()
    new_content = re.sub(r'__version__ = \".*\"', f'__version__ = \"{version}\"', content)
    VERSION_FILE.write_text(new_content)
    print(f\"Updated version to {version} in {VERSION_FILE}\")

def update_release_notes(version: str) -> None:
    lines = RELEASE_NOTES_FILE.read_text().splitlines()
    
    # Find \"## Latest Changes\" and the first version header
    latest_changes_idx = -1
    first_version_idx = -1
    
    for i, line in enumerate(lines):
        if line.strip() == \"## Latest Changes\":
            latest_changes_idx = i
        if first_version_idx == -1 and re.match(r\"^## \\d+\\.\\d+\\.\\d+\", line.strip()):
            first_version_idx = i
            break
            
    if latest_changes_idx == -1:
        print(\"Could not find '## Latest Changes' in release notes\")
        sys.exit(1)
        
    if first_version_idx == -1:
        # If no previous version exists, we take everything after \"## Latest Changes\"
        content_start = latest_changes_idx + 1
        content_end = len(lines)
    else:
        content_start = latest_changes_idx + 1
        content_end = first_version_idx
        
    # Extract content of \"Latest Changes\"
    latest_changes_content = lines[content_start:content_end]
    
    # Remove empty lines at start and end of content
    while latest_changes_content and not latest_changes_content[0].strip():
        latest_changes_content.pop(0)
    while latest_changes_content and not latest_changes_content[-1].strip():
        latest_changes_content.pop()
        
    # Construct new lines
    # 1. Keep everything up to \"## Latest Changes\"
    new_lines = lines[:latest_changes_idx + 1]
    # 2. Add a blank line after \"## Latest Changes\"
    new_lines.append(\"\")
    # 3. Insert the new version header and its content
    new_lines.append(f\"## {version}\")
    new_lines.append(\"\")
    new_lines.extend(latest_changes_content)
    new_lines.append(\"\")
    # 4. Add the rest of the file from the first version header onwards
    if first_version_idx != -1:
        new_lines.extend(lines[first_version_idx:])
    
    RELEASE_NOTES_FILE.write_text(\"\\n\".join(new_lines) + \"\\n\")
    print(f\"Updated release notes for version {version}\")

def main():
    if len(sys.argv) != 2:
        print(\"Usage: python scripts/release.py <version>\")
        sys.exit(1)
        
    version = sys.argv[1]
    update_version(version)
    update_release_notes(version)

if __name__ == \"__main__\":
    main()
```

`filepath`: `"scripts/release.py"`

**Result**

**ok** · `filepath`: "scripts/release.py" · `size`: 2831

> 🗜️ **Context compacted** · +195.6 s · 18 events summarised, 5185 prompt tokens → 861 summary tokens

<details><summary>Summary the model saw from here on</summary>

```text
The user wants a summary of the conversation between the user and the AI agent.

1.  **Goal:** The agent was tasked to "Automate release preparation" for the `fastapi/fastapi` repository.
2.  **Initial Analysis:** The agent identified that the task is based on a PR from another repository (`asyncer/pull/608`), which it cannot access.
3.  **Investigation:**
    *   The agent checked existing scripts in `scripts/` and found `scripts/add_latest_release_date.py`, which adds the date to the latest release header in `docs/en/docs/release-notes.md`.
    *   The agent identified that the version is defined in `fastapi/__init__.py` (e.g., `__version__ = "0.136.3"`).
    *   The agent analyzed the structure of `docs/en/docs/release-notes.md` and noted a "Latest Changes" section that collects changes for the next release.
4.  **Proposed Solution:** The agent hypothesized that "Automate release preparation" involves:
    *   Updating the version in `fastapi/__init__.py`.
    *   Moving the content from the "Latest Changes" section in `docs/en/docs/release-notes.md` to a new version header (e.g., `## 0.136.4`).
5.  **Current Status:** The agent has analyzed the problem and formulated a plan to create a `scripts/release.py` script to handle these tasks. No code has been implemented yet.
6.  **Unresolved:** The actual implementation of the script and verification.

Summary structure:
- **Objective:** Automate release preparation for FastAPI.
- **Key Findings:**
    - Version is stored in `fastapi/__init__.py`.
    - Release notes are in `docs/en/docs/release-notes.md` with a "Latest Changes" section for pending releases.
    - An existing script `scripts/add_latest_release_date.py` handles adding dates to release headers.
- **Decision/Plan:** The agent plans to create a `scripts/release.py` script to update the version in `__init__.py` and migrate "Latest Changes" to a new version header in the release notes.
- **Unresolved:** Implementation and verification of the automation script.The conversation focuses on a task to **automate release preparation** for the `fastapi/fastapi` repository.

### Key Information & Analysis
- **Current Process:** The agent identified that the version is defined in `fastapi/__init__.py` and release notes are maintained in `docs/en/docs/release-notes.md`.
- **Existing Tools:** There is an existing script, `scripts/add_latest_release_date.py`, which adds the current date to the most recent release header in the release notes.
- **Release Note Structure:** The agent noted that the release notes contain a `## Latest Changes` section where updates for the upcoming release are gathered. When a release occurs, this content should be moved under a new version header (e.g., `## 0.136.4`).

### Decisions Made
- **Proposed Implementation:** The agent decided to implement a new script, `scripts/release.py`, to automate the following steps:
    1. Update the `__version__` string in `fastapi/__init__.py`.
    2. Migrate the content from the `## Latest Changes` section in `docs/en/docs/release-notes.md` to a newly created version header.
    3. Reset the `## Latest Changes` section for the next cycle.

### Unresolved Tasks
- **Implementation:** The `scripts/release.py` script has not yet been written.
- **Verification:** The agent needs to implement and test the script to ensure it correctly modifies the version and release notes without corrupting the files.
```

</details>

### 13. `run_command` · call 12 · swe_toolkit_coder

_+229.2 s · 6,591 in / 132 out_

**Thought**

> Now I should test it.
> I'll create a temporary version of `fastapi/__init__.py` and `docs/en/docs/release-notes.md` to test the script.
> Wait, I can just use the real files and then revert the changes.
> But it's safer to use temporary files.
>
> Actually, I can just run it and then `git checkout` the files.
>
> Let's try running it with a dummy version.

**Call**

```bash
python3 scripts/release.py 0.136.4
```

**Result**

**error** · `error_type`: CommandError · `exit_code`: 1

error_message:

```text
  File "/tmp/swegemma_sandbox_18919cf9-9b7_3fikx09h/workspace/scripts/release.py", line 1
    \"\"\"Automate release preparation by updating version in __init__.py and release-notes.md.\"\"\"
     ^
SyntaxError: unexpected character after line continuation character
```

### 14. `read_file` · call 13 · swe_toolkit_coder

_+232.3 s · 6,957 in / 99 out_

**Thought**

> Ah, I see what happened. I used `write_file` and it seems it might have escaped the quotes in a way that caused a SyntaxError.
> Wait, the error message shows `\"\"\"`. This means the quotes were literally written as `\"\"\"` instead of `"""`.
>
> Let me check the content of `scripts/release.py`.

**Call**

`filepath`: `"scripts/release.py"`

**Result**

**ok** · `filepath`: "scripts/release.py" · `start_line`: 1 · `end_line`: 78 · `total_lines`: 78 · `is_truncated`: false

content:

```python
\"\"\"Automate release preparation by updating version in __init__.py and release-notes.md.\"\"\"

import re
import sys
from pathlib import Path

VERSION_FILE = Path(\"fastapi/__init__.py\")
RELEASE_NOTES_FILE = Path(\"docs/en/docs/release-notes.md\")

def update_version(version: str) -> None:
    content = VERSION_FILE.read_text()
    new_content = re.sub(r'__version__ = \".*\"', f'__version__ = \"{version}\"', content)
    VERSION_FILE.write_text(new_content)
    print(f\"Updated version to {version} in {VERSION_FILE}\")

def update_release_notes(version: str) -> None:
    lines = RELEASE_NOTES_FILE.read_text().splitlines()
    
    # Find \"## Latest Changes\" and the first version header
    latest_changes_idx = -1
    first_version_idx = -1
    
    for i, line in enumerate(lines):
        if line.strip() == \"## Latest Changes\":
            latest_changes_idx = i
        if first_version_idx == -1 and re.match(r\"^## \\d+\\.\\d+\\.\\d+\", line.strip()):
            first_version_idx = i
            break
            
    if latest_changes_idx == -1:
        print(\"Could not find '## Latest Changes' in release notes\")
        sys.exit(1)
        
    if first_version_idx == -1:
        # If no previous version exists, we take everything after \"## Latest Changes\"
        content_start = latest_changes_idx + 1
        content_end = len(lines)
    else:
        content_start = latest_changes_idx + 1
        content_end = first_version_idx
        
    # Extract content of \"Latest Changes\"
    latest_changes_content = lines[content_start:content_end]
    
    # Remove empty lines at start and end of content
    while latest_changes_content and not latest_changes_content[0].strip():
        latest_changes_content.pop(0)
    while latest_changes_content and not latest_changes_content[-1].strip():
        latest_changes_content.pop()
        
    # Construct new lines
    # 1. Keep everything up to \"## Latest Changes\"
    new_lines = lines[:latest_changes_idx + 1]
    # 2. Add a blank line after \"## Latest Changes\"
    new_lines.append(\"\")
    # 3. Insert the new version header and its content
    new_lines.append(f\"## {version}\")
    new_lines.append(\"\")
    new_lines.extend(latest_changes_content)
    new_lines.append(\"\")
    # 4. Add the rest of the file from the first version header onwards
    if first_version_idx != -1:
        new_lines.extend(lines[first_version_idx:])
    
    RELEASE_NOTES_FILE.write_text(\"\\n\".join(new_lines) + \"\\n\")
    print(f\"Updated release notes for version {version}\")

def main():
    if len(sys.argv) != 2:
        print(\"Usage: python scripts/release.py <version>\")
        sys.exit(1)
        
    version = sys.argv[1]
    update_version(version)
    update_release_notes(version)

if __name__ == \"__main__\":
    main()
```

### 15. `run_command` · call 14 · swe_toolkit_coder

_+259.9 s · 8,068 in / 960 out_

**Thought**

> Wow, `write_file` really messed up the quotes. It seems it escaped them.
> I should use the heredoc method with `run_command` to write the file.

**Call**

```bash
python3 -c '
import os

content = \"\"\"\"\"\"Automate release preparation by updating version in __init__.py and release-notes.md.\"\"\"\"\"\"

import re
import sys
from pathlib import Path

VERSION_FILE = Path(\"fastapi/__init__.py\")
RELEASE_NOTES_FILE = Path(\"docs/en/docs/release-notes.md\")

def update_version(version: str) -> None:
    content = VERSION_FILE.read_text()
    new_content = re.sub(r\"__version__ = \".*\"\", f\"__version__ = \"{version}\"\", content)
    VERSION_FILE.write_text(new_content)
    print(f\"Updated version to {version} in {VERSION_FILE}\")

def update_release_notes(version: str) -> None:
    lines = RELEASE_NOTES_FILE.read_text().splitlines()
    
    # Find \"## Latest Changes\" and the first version header
    latest_changes_idx = -1
    first_version_idx = -1
    
    for i, line in enumerate(lines):
        if line.strip() == \"## Latest Changes\":
            latest_changes_idx = i
        if first_version_idx == -1 and re.match(r\"^## \\d+\\.\\d+\\.\\d+\", line.strip()):
            first_version_idx = i
            break
            
    if latest_changes_idx == -1:
        print(\"Could not find '## Latest Changes' in release notes\")
        sys.exit(1)
        
    if first_version_idx == -1:
        # If no previous version exists, we take everything after \"## Latest Changes\"
        content_start = latest_changes_idx + 1
        content_end = len(lines)
    else:
        content_start = latest_changes_idx + 1
        content_end = first_version_idx
        
    # Extract content of \"Latest Changes\"
    latest_changes_content = lines[content_start:content_end]
    
    # Remove empty lines at start and end of content
    while latest_changes_content and not latest_changes_content[0].strip():
        latest_changes_content.pop(0)
    while latest_changes_content and not latest_changes_content[-1].strip():
        latest_changes_content.pop()
        
    # Construct new lines
    # 1. Keep everything up to \"## Latest Changes\"
    new_lines = lines[:latest_changes_idx + 1]
    # 2. Add a blank line after \"## Latest Changes\"
    new_lines.append(\"\")
    # 3. Insert the new version header and its content
    new_lines.append(f\"## {version}\")
    new_lines.append(\"\")
    new_lines.extend(latest_changes_content)
    new_lines.append(\"\")
    # 4. Add the rest of the file from the first version header onwards
    if first_version_idx != -1:
        new_lines.extend(lines[first_version_idx:])
    
    RELEASE_NOTES_FILE.write_text(\"\\n\".join(new_lines) + \"\\n\")
    print(f\"Updated release notes for version {version}\")

def main():
    if len(sys.argv) != 2:
        print(\"Usage: python scripts/release.py <version>\")
        sys.exit(1)
        
    version = sys.argv[1]
    update_version(version)
    update_release_notes(version)

if __name__ == \"__main__\":
    main()
\"\"\"\"\"\"
with open(\"scripts/release.py\", \"w\") as f:
    f.write(content)
'
```

**Result**

**error** · `error_type`: CommandError · `exit_code`: 1

error_message:

```text
  File "<string>", line 4
    content = \"\"\"\"\"\"Automate release preparation by updating version in __init__.py and release-notes.md.\"\"\"\"\"\"
               ^
SyntaxError: unexpected character after line continuation character
```

### 16. `run_command` · call 15 · swe_toolkit_coder

_+289.5 s · 9,226 in / 1,010 out_

**Thought**

> I'm struggling with writing the file using `run_command` with a python heredoc because of the quotes.
> Let's use `write_file` again, but I'll be very careful with the content.
> Wait, `write_file` should work if I just pass the string. The previous `write_file` call had `\"` in the content, which might have been interpreted as escaped quotes by the tool.
>
> Let me try `write_file` again, but this time I'll use a simpler string without too many quotes if possible, or just use a different way.
>
> Actually, the best way to write a file with quotes is to use a heredoc in `run_command` with `cat`.

**Call**

```bash
cat << 'EOF' > scripts/release.py
"""Automate release preparation by updating version in __init__.py and release-notes.md."""

import re
import sys
from pathlib import Path

VERSION_FILE = Path("fastapi/__init__.py")
RELEASE_NOTES_FILE = Path("docs/en/docs/release-notes.md")

def update_version(version: str) -> None:
    content = VERSION_FILE.read_text()
    new_content = re.sub(r'__version__ = ".*"', f'__version__ = "{version}"', content)
    VERSION_FILE.write_text(new_content)
    print(f"Updated version to {version} in {VERSION_FILE}")

def update_release_notes(version: str) -> None:
    lines = RELEASE_NOTES_FILE.read_text().splitlines()
    
    # Find "## Latest Changes" and the first version header
    latest_changes_idx = -1
    first_version_idx = -1
    
    for i, line in enumerate(lines):
        if line.strip() == "## Latest Changes":
            latest_changes_idx = i
        if first_version_idx == -1 and re.match(r"^## \d+\.\d+\.\d+", line.strip()):
            first_version_idx = i
            break
            
    if latest_changes_idx == -1:
        print("Could not find '## Latest Changes' in release notes")
        sys.exit(1)
        
    if first_version_idx == -1:
        # If no previous version exists, we take everything after "## Latest Changes"
        content_start = latest_changes_idx + 1
        content_end = len(lines)
    else:
        content_start = latest_changes_idx + 1
        content_end = first_version_idx
        
    # Extract content of "Latest Changes"
    latest_changes_content = lines[content_start:content_end]
    
    # Remove empty lines at start and end of content
    while latest_changes_content and not latest_changes_content[0].strip():
        latest_changes_content.pop(0)
    while latest_changes_content and not latest_changes_content[-1].strip():
        latest_changes_content.pop()
        
    # Construct new lines
    # 1. Keep everything up to "## Latest Changes"
    new_lines = lines[:latest_changes_idx + 1]
    # 2. Add a blank line after "## Latest Changes"
    new_lines.append("")
    # 3. Insert the new version header and its content
    new_lines.append(f"## {version}")
    new_lines.append("")
    new_lines.extend(latest_changes_content)
    new_lines.append("")
    # 4. Add the rest of the file from the first version header onwards
    if first_version_idx != -1:
        new_lines.extend(lines[first_version_idx:])
    
    RELEASE_NOTES_FILE.write_text("\n".join(new_lines) + "\n")
    print(f"Updated release notes for version {version}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python scripts/release.py <version>")
        sys.exit(1)
        
    version = sys.argv[1]
    update_version(version)
    update_release_notes(version)

if __name__ == "__main__":
    main()
EOF
```

**Result**

**ok** · `exit_code`: 0

### 17. `run_command` · call 16 · swe_toolkit_coder

_+291.4 s · 10,270 in / 41 out_

**Thought**

> Now let's test it.

**Call**

```bash
python3 scripts/release.py 0.136.4
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
Updated version to 0.136.4 in fastapi/__init__.py
Updated release notes for version 0.136.4
```

### 18. `read_file` · call 17 · swe_toolkit_coder

_+293.4 s · 10,380 in / 59 out_

**Thought**

> It worked! Now let's verify the changes.
>
> Check `fastapi/__init__.py`:

**Call**

`filepath`: `"fastapi/__init__.py"`

`start_line`: `1`

`end_line`: `20`

**Result**

**ok** · `filepath`: "fastapi/__init__.py" · `start_line`: 1 · `end_line`: 20 · `total_lines`: 25 · `is_truncated`: false

content:

```python
"""FastAPI framework, high performance, easy to learn, fast to code, ready for production"""

__version__ = "0.136.4"

from starlette import status as status

from .applications import FastAPI as FastAPI
from .background import BackgroundTasks as BackgroundTasks
from .datastructures import UploadFile as UploadFile
from .exceptions import HTTPException as HTTPException
from .exceptions import WebSocketException as WebSocketException
from .param_functions import Body as Body
from .param_functions import Cookie as Cookie
from .param_functions import Depends as Depends
from .param_functions import File as File
from .param_functions import Form as Form
from .param_functions import Header as Header
from .param_functions import Path as Path
from .param_functions import Query as Query
from .param_functions import Security as Security
```

### 19. `read_file` · call 18 · swe_toolkit_coder

_+295.5 s · 10,708 in / 63 out_

**Thought**

> Version updated correctly.
>
> Now check `docs/en/docs/release-notes.md`.

**Call**

`end_line`: `50`

`filepath`: `"docs/en/docs/release-notes.md"`

`start_line`: `1`

**Result**

**ok** · `filepath`: "docs/en/docs/release-notes.md" · `start_line`: 1 · `end_line`: 50 · `total_lines`: 6931 · `is_truncated`: false

content:

```markdown
---
hide:
  - navigation
---

# Release Notes

## Latest Changes

## 0.136.4

### Docs

* ✏️ Use `Annotated` in inline example in `docs/en/docs/tutorial/body-multiple-params.md`. PR [#15591](https://github.com/fastapi/fastapi/pull/15591) by [@TheArchons](https://github.com/TheArchons).
* 📝 Remove "NGINX Unit" from the list of ASGI-servers in docs. PR [#15475](https://github.com/fastapi/fastapi/pull/15475) by [@angryfoxx](https://github.com/angryfoxx).
* 📝 Update `docs/en/docs/tutorial/security/oauth2-jwt.md`. PR [#14781](https://github.com/fastapi/fastapi/pull/14781) by [@zadevhub](https://github.com/zadevhub).

### Internal

* 🔥 Remove slim package stub, deprecated for a while. PR [#15649](https://github.com/fastapi/fastapi/pull/15649) by [@tiangolo](https://github.com/tiangolo).
* ⬆ Bump authlib from 1.6.11 to 1.7.2. PR [#15512](https://github.com/fastapi/fastapi/pull/15512) by [@dependabot[bot]](https://github.com/apps/dependabot).
* ⬆ Bump pymdown-extensions from 10.21.2 to 10.21.3. PR [#15569](https://github.com/fastapi/fastapi/pull/15569) by [@dependabot[bot]](https://github.com/apps/dependabot).
* ⬆ Bump CodSpeedHQ/action from 4.14.0 to 4.15.1. PR [#15513](https://github.com/fastapi/fastapi/pull/15513) by [@dependabot[bot]](https://github.com/apps/dependabot).
* ⬆ Bump python-multipart from 0.0.26 to 0.0.29. PR [#15595](https://github.com/fastapi/fastapi/pull/15595) by [@dependabot[bot]](https://github.com/apps/dependabot).
* 🔒️ Improve GitHub actions security. PR [#15607](https://github.com/fastapi/fastapi/pull/15607) by [@YuriiMotov](https://github.com/YuriiMotov).
* ⚰️ Remove ruff and coverage ignores for non-existing files. PR [#15610](https://github.com/fastapi/fastapi/pull/15610) by [@YuriiMotov](https://github.com/YuriiMotov).
* ✅ Use custom `changing_dir` instead of `CLIRunner.isolated_filesystem` to set working dir. PR [#15616](https://github.com/fastapi/fastapi/pull/15616) by [@YuriiMotov](https://github.com/YuriiMotov).
* ✅ Add `httpx2` test dependency to avoid deprecation warning. PR [#15603](https://github.com/fastapi/fastapi/pull/15603) by [@YuriiMotov](https://github.com/YuriiMotov).
* ⬆ Bump the python-packages group with 15 updates. PR [#15594](https://github.com/fastapi/fastapi/pull/15594) by [@dependabot[bot]](https://github.com/apps/dependabot).
* 👷 Configure Dependabot to group updates and update weekly. PR [#15560](https://github.com/fastapi/fastapi/pull/15560) by [@YuriiMotov](https://github.com/YuriiMotov).

## 0.136.3 (2026-05-23)

### Refactors

* ♻️ Do not accept underscore headers when using `convert_underscores=True` (the default). PR [#15589](https://github.com/fastapi/fastapi/pull/15589) by [@tiangolo](https://github.com/tiangolo).

## 0.136.2 (2026-05-23)

### Refactors

* ♻️ Validate Server Sent Event fields to avoid applications from sending broken data. PR [#15588](https://github.com/fastapi/fastapi/pull/15588) by [@tiangolo](https://github.com/tiangolo).

### Docs

* 📝 Document `--entrypoint` CLI option. PR [#15464](https://github.com/fastapi/fastapi/pull/15464) by [@YuriiMotov](https://github.com/YuriiMotov).
* 📝 Update and simplify docs about help and management. PR [#15583](https://github.com/fastapi/fastapi/pull/15583) by [@tiangolo](https://github.com/tiangolo).
* 📝 Add docs references to central contributing docs. PR [#15580](https://github.com/fastapi/fastapi/pull/15580) by [@tiangolo](https://github.com/tiangolo).
* 📝 Update security policy. PR [#15577](https://github.com/fastapi/fastapi/pull/15577) by [@tiangolo](https://github.com/tiangolo).
* 🍱 Update sponsors: TalorData image. PR [#15562](https://github.com/fastapi/fastapi/pull/15562) by [@tiangolo](https://github.com/tiangolo).
```

### 20. `run_command` · call 19 · swe_toolkit_coder

_+298.6 s · 12,306 in / 64 out_

**Thought**

> The release notes are updated correctly.
>
> Now I should revert the changes to the files, as I only wanted to test the script.

**Call**

```bash
git checkout fastapi/__init__.py docs/en/docs/release-notes.md
```

**Result**

**ok** · `exit_code`: 0

stderr:

```text
Updated 2 paths from the index
```

> ⚠️ Budget: Only 10 tool call(s) remaining (19/29 used). Finalize your edits and call submit_patch soon.

### 21. `run_command` · call 20 · swe_toolkit_coder

_+300.7 s · 12,450 in / 66 out_

**Thought**

> Now I'm confident in the script.
> I'll run `python3 .git/g4t/finish.py` and then `submit_patch`.

**Call**

```bash
python3 .git/g4t/finish.py
```

**Result**

**ok** · `exit_code`: 0

stdout:

```text
Changed source files: none
New files in the patch: scripts/release.py
FINISH: ready for submit_patch (compiles and imports)
```

> ⚠️ Budget: Only 9 tool call(s) remaining (20/29 used). Finalize your edits and call submit_patch soon.

### 22. `submit_patch` · free · swe_toolkit_coder

_+302.8 s · 12,621 in / 58 out_

**Thought**

> Wait, `finish.py` says "Changed source files: none". This is because I only added a new file `scripts/release.py`. This is correct.
>
> I'll submit the patch now.

**Call**

_No arguments._

**Result**

**ok** · `patch_size`: 3009 · `files_changed`: 1

### 23. Text reply · swe_toolkit_coder

_+305.1 s · 12,716 in / 75 out_

> The patch has been submitted.

### 24. Final reply · swe_toolkit_coder

_+305.1 s_

> The `scripts/release.py` script has been implemented to automate the release preparation process, including updating the version in `fastapi/__init__.py` and migrating the content from the `## Latest Changes` section to a new version header in `docs/en/docs/release-notes.md`.

## Grader

Resolved: **no**, exit code 2.

```text
ERROR tests/test_prepare_release.py
```

<details><summary>Full test output</summary>

```text
STDOUT:

==================================== ERRORS ====================================
________________ ERROR collecting tests/test_prepare_release.py ________________
ImportError while importing test module '/tmp/swegemma_sandbox_3caef56e-a6c_vdh14gdj/workspace/tests/test_prepare_release.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/lib/python3.12/importlib/__init__.py:90: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_prepare_release.py:7: in <module>
    from scripts.prepare_release import (
E   ModuleNotFoundError: No module named 'scripts.prepare_release'
- generated xml file: /tmp/swegemma_sandbox_3caef56e-a6c_vdh14gdj/tmp/_swegemma_junit_8a40d120d2f5.xml -
=========================== short test summary info ============================
ERROR tests/test_prepare_release.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.28s

STDERR:
```

</details>

## Submitted patch

```diff
diff --git a/scripts/release.py b/scripts/release.py
new file mode 100644
index 000000000..5f55edec7
--- /dev/null
+++ b/scripts/release.py
@@ -0,0 +1,78 @@
+"""Automate release preparation by updating version in __init__.py and release-notes.md."""
+
+import re
+import sys
+from pathlib import Path
+
+VERSION_FILE = Path("fastapi/__init__.py")
+RELEASE_NOTES_FILE = Path("docs/en/docs/release-notes.md")
+
+def update_version(version: str) -> None:
+    content = VERSION_FILE.read_text()
+    new_content = re.sub(r'__version__ = ".*"', f'__version__ = "{version}"', content)
+    VERSION_FILE.write_text(new_content)
+    print(f"Updated version to {version} in {VERSION_FILE}")
+
+def update_release_notes(version: str) -> None:
+    lines = RELEASE_NOTES_FILE.read_text().splitlines()
+    
+    # Find "## Latest Changes" and the first version header
+    latest_changes_idx = -1
+    first_version_idx = -1
+    
+    for i, line in enumerate(lines):
+        if line.strip() == "## Latest Changes":
+            latest_changes_idx = i
+        if first_version_idx == -1 and re.match(r"^## \d+\.\d+\.\d+", line.strip()):
+            first_version_idx = i
+            break
+            
+    if latest_changes_idx == -1:
+        print("Could not find '## Latest Changes' in release notes")
+        sys.exit(1)
+        
+    if first_version_idx == -1:
+        # If no previous version exists, we take everything after "## Latest Changes"
+        content_start = latest_changes_idx + 1
+        content_end = len(lines)
+    else:
+        content_start = latest_changes_idx + 1
+        content_end = first_version_idx
+        
+    # Extract content of "Latest Changes"
+    latest_changes_content = lines[content_start:content_end]
+    
+    # Remove empty lines at start and end of content
+    while latest_changes_content and not latest_changes_content[0].strip():
+        latest_changes_content.pop(0)
+    while latest_changes_content and not latest_changes_content[-1].strip():
+        latest_changes_content.pop()
+        
+    # Construct new lines
+    # 1. Keep everything up to "## Latest Changes"
+    new_lines = lines[:latest_changes_idx + 1]
+    # 2. Add a blank line after "## Latest Changes"
+    new_lines.append("")
+    # 3. Insert the new version header and its content
+    new_lines.append(f"## {version}")
+    new_lines.append("")
+    new_lines.extend(latest_changes_content)
+    new_lines.append("")
+    # 4. Add the rest of the file from the first version header onwards
+    if first_version_idx != -1:
+        new_lines.extend(lines[first_version_idx:])
+    
+    RELEASE_NOTES_FILE.write_text("\n".join(new_lines) + "\n")
+    print(f"Updated release notes for version {version}")
+
+def main():
+    if len(sys.argv) != 2:
+        print("Usage: python scripts/release.py <version>")
+        sys.exit(1)
+        
+    version = sys.argv[1]
+    update_version(version)
+    update_release_notes(version)
+
+if __name__ == "__main__":
+    main()
```
