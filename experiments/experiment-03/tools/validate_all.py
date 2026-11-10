"""Validate many disguised tasks, each in its own Linux container with a PyPI test environment.

    python3 -I tools/validate_all.py SNAPSHOTS_DIR TASKS_JSONL DISG_DIR TASK_LIST OUT_JSONL

For every original task ID in TASK_LIST it starts a python:3.13-slim container (plus git, built
once as g4dac-val:1), builds a venv with the original project's runtime requirements, as its
pyproject.toml states them, plus a fixed list of test packages for that repository, and runs
validate_disguise.py against the original snapshot and DISG_DIR. The project itself is left out
of the venv, so a missed rename fails loudly. Each task's report is appended to OUT_JSONL.

The environment comes from PyPI, capped by scorer-constraints.txt at the newest version of each
package in the competition wheelhouse. It is still not the scorer's, so some tests may fail in both
copies for version reasons. validate_disguise.py compares the two copies in the same venv, so
that drift is shared; the run notebook's check mode on Kaggle is the scorer-like check.

    python3 -I validate_all.py inner ORIG_TGZ TASKS_JSONL ORIG_ID DISG_DIR   (inside the container)
"""
import json
import os
import re
import subprocess
import sys
import tarfile
import time
import tomllib
from pathlib import Path

IMAGE = 'g4dac-val:1'
DOCKERFILE = 'FROM python:3.13-slim\nRUN apt-get update -qq && apt-get install -y -qq --no-install-recommends git && rm -rf /var/lib/apt/lists/*\n'
OWN = {'fastapi/fastapi': 'fastapi', 'Textualize/rich': 'rich', 'psf/requests': 'requests', 'encode/httpx': 'httpx'}
# requests declares its requirements in setup.py, so they are listed here.
RUNTIME = {'psf/requests': ['urllib3<3', 'idna', 'charset_normalizer', 'certifi', 'PySocks']}
TEST = {
    'fastapi/fastapi': ['httpx', 'dirty-equals', 'inline-snapshot', 'sqlalchemy', 'python-multipart', 'email-validator',
                        'pyyaml', 'jinja2', 'orjson', 'ujson', 'anyio', 'trio', 'pyjwt', 'passlib', 'flask', 'a2wsgi',
                        'itsdangerous', 'sqlmodel', 'typer'],
    'Textualize/rich': ['typing_extensions', 'attrs'],
    'psf/requests': ['pytest-httpbin', 'pytest-mock', 'trustme', 'werkzeug', 'flask'],
    'encode/httpx': ['trustme', 'uvicorn', 'chardet', 'rich', 'click', 'pygments', 'brotli', 'zstandard', 'h2',
                     'socksio', 'trio', 'anyio'],
}
CALIBRATION = {'rich_3782': ['pygments==2.19.2']}


def poetry_to_pep440(spec):
    spec = spec if isinstance(spec, str) else spec.get('version', '')
    match = re.fullmatch(r'\^(\d+)(\.\d+)?(\.\d+)?', spec.strip())
    if match:
        return f'>={spec.strip()[1:]},<{int(match.group(1)) + 1}'
    return '' if spec.strip() == '*' else spec


def runtime_requirements(orig_tgz, repo):
    if repo in RUNTIME:
        return RUNTIME[repo]
    with tarfile.open(orig_tgz) as tf:
        member = next(m for m in tf.getmembers() if m.name in ('./pyproject.toml', 'pyproject.toml'))
        project = tomllib.loads(tf.extractfile(member).read().decode())
    reqs = list(project.get('project', {}).get('dependencies', []))
    poetry = project.get('tool', {}).get('poetry', {}).get('dependencies', {})
    reqs += [n + poetry_to_pep440(s) for n, s in poetry.items()
             if n != 'python' and not (isinstance(s, dict) and s.get('optional'))]
    return [r for r in reqs if re.split(r'[\s<>=!~;\[]', r, maxsplit=1)[0].lower().replace('_', '-') != OWN[repo]]


def inner(orig_tgz, tasks_jsonl, orig_id, disg_dir):
    task = next(t for t in map(json.loads, open(tasks_jsonl)) if t['instance_id'] == orig_id)
    repo = task['repo']
    # pytest-timeout: the scorer image has it, and fastapi's strict pytest config names its option.
    core = ['pytest', 'pytest-timeout'] + runtime_requirements(orig_tgz, repo) + CALIBRATION.get(orig_id, [])
    subprocess.run([sys.executable, '-m', 'venv', '/v'], check=True)
    # Capped at the competition wheelhouse's newest versions, as the scorer's base image is.
    pip = ['/v/bin/pip', 'install', '-q', '--disable-pip-version-check', '-c', '/tools/scorer-constraints.txt']
    subprocess.run(pip + core, check=True, capture_output=True)
    missing = []
    if subprocess.run(pip + core + TEST[repo], capture_output=True).returncode != 0:
        for extra in TEST[repo]:   # one at a time: a package that conflicts with the core pins is skipped
            if subprocess.run(pip + core + [extra], capture_output=True).returncode != 0:
                missing.append(extra)
    pins = subprocess.run(['/v/bin/pip', 'freeze'], capture_output=True, text=True).stdout.split()
    res = subprocess.run([sys.executable, '-I', '/tools/validate_disguise.py', orig_tgz, tasks_jsonl, orig_id, disg_dir,
                          '/v/bin/python'], capture_output=True, text=True)
    try:
        report = json.loads(res.stdout)
    except json.JSONDecodeError:
        report = {'original': orig_id, 'ok': False, 'error': (res.stdout + res.stderr)[-2000:]}
    report['env_skipped'] = missing
    report['env'] = [p for p in pins if re.match(r'(starlette|pydantic|httpcore|pygments|urllib3|markdown-it-py)==', p, re.I)]
    print(json.dumps(report))


def host(snapshots, tasks_jsonl, disg_dir, task_list, out_jsonl):
    here = Path(__file__).resolve().parent
    if subprocess.run(['docker', 'image', 'inspect', IMAGE], capture_output=True).returncode != 0:
        subprocess.run(['docker', 'build', '-q', '-t', IMAGE, '-'], input=DOCKERFILE, text=True, check=True)
    done = set()
    if Path(out_jsonl).exists():
        done = {json.loads(l)['original'] for l in open(out_jsonl) if l.strip()}
    for orig_id in Path(task_list).read_text().split():
        if orig_id in done:
            continue
        start = time.time()
        cmd = ['docker', 'run', '--rm', '--memory', '4g', '--cpus', '2',
               '-v', f'{here}:/tools:ro', '-v', f'{Path(snapshots).resolve()}:/snap:ro',
               '-v', f'{Path(tasks_jsonl).resolve()}:/tasks.jsonl:ro', '-v', f'{Path(disg_dir).resolve()}:/disg:ro',
               '-v', 'g4dac-pip-cache:/root/.cache/pip', IMAGE,
               'python', '-I', '/tools/validate_all.py', 'inner', f'/snap/{orig_id}.tgz', '/tasks.jsonl', orig_id, '/disg']
        res = subprocess.run(cmd, capture_output=True, text=True)
        try:
            report = json.loads(res.stdout.strip().splitlines()[-1])
        except (IndexError, json.JSONDecodeError):
            report = {'original': orig_id, 'ok': False, 'error': (res.stdout + res.stderr)[-2000:]}
        report['seconds'] = round(time.time() - start)
        with open(out_jsonl, 'a') as out:
            out.write(json.dumps(report) + '\n')
        print(f"{orig_id}: ok={report.get('ok')} fail_to_pass={report.get('fail_to_pass')} "
              f"before={report.get('before')} after={report.get('after')} skipped={report.get('env_skipped')} "
              f"{report.get('error', '')[:200]} ({report['seconds']} s)", flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'inner':
        inner(*sys.argv[2:6])
    else:
        host(*sys.argv[1:6])
