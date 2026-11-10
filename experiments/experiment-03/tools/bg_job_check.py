"""G1 for M2: does a background job started by one run_command call outlive that call?

Needs the docker Python package and a running Docker daemon; results are in results.md, E4.

    python3 -I tools/bg_job_check.py docker       # host: swegemma's Docker sandbox wrapper
    python3 -I tools/bg_job_check.py subprocess   # host: runs the subprocess case inside a Linux container
    python3 -I tools/bg_job_check.py inner        # (inside that container) the subprocess runner itself

Each case is one run_command call that starts a job which sleeps 4 s and then writes a marker
file. The call's own duration and status are recorded; 6 s after it returns, a second call
checks for the marker. Command wrappers are copied from swegemma 0.2.11:
- Docker: exec_run(['/bin/bash', '-c', 'timeout -k 5s T /bin/bash -c CMD']) in a container
  started as python:3.13-slim, sleep infinity, network none, 4g, 2 CPUs;
- subprocess: adk_eval_core execute_subprocess_command: Popen(['/bin/bash', '-c', CMD],
  start_new_session=True, pipes), communicate(timeout), and killpg of the call's group in
  finally, after every call.
"""
import contextlib
import json
import os
import shlex
import signal
import subprocess
import sys
import time

ORACLE_TEST = ("import time, unittest\n"
               "class T(unittest.TestCase):\n"
               "    def test_slow(self):\n"
               "        time.sleep(3)\n"
               "        self.assertEqual(1, 1)\n")
SETUP = f"mkdir -p /workspace/t && printf %s {shlex.quote(ORACLE_TEST)} > /workspace/t/test_slow.py"
BG = '> /dev/null 2>&1 < /dev/null &'
CASES = [
    ('plain &, output not redirected', '(sleep 4; echo ok > /tmp/m1) &', 30, 'cat /tmp/m1'),
    ('&, output redirected', f'(sleep 4; echo ok > /tmp/m2) {BG}', 30, 'cat /tmp/m2'),
    ('nohup, redirected', f'nohup bash -c "sleep 4; echo ok > /tmp/m3" {BG}', 30, 'cat /tmp/m3'),
    ('setsid, redirected', f'setsid bash -c "sleep 4; echo ok > /tmp/m4" {BG}', 30, 'cat /tmp/m4'),
    ('&, redirected; the call then times out', f'(sleep 4; echo ok > /tmp/m5) {BG} sleep 60', 2, 'cat /tmp/m5'),
    ('setsid; the call then times out', f'setsid bash -c "sleep 4; echo ok > /tmp/m6" {BG} sleep 60', 2, 'cat /tmp/m6'),
    ('setsid unittest oracle (3 s test)',
     f'setsid bash -c "cd /workspace/t && python -m unittest test_slow > /tmp/oracle.log 2>&1; echo rc=\\$? > /tmp/oracle.rc" {BG}',
     30, 'cat /tmp/oracle.rc && tail -1 /tmp/oracle.log'),
    ('setsid, waits for the job to write its pid',
     f'setsid bash -c "echo \\$\\$ > /tmp/m8.pid; sleep 4; echo ok > /tmp/m8" {BG} '
     'for i in $(seq 100); do test -s /tmp/m8.pid && break; sleep 0.05; done; cat /tmp/m8.pid',
     30, 'cat /tmp/m8'),
    ('python Popen, start_new_session',
     'python3 -c ' + shlex.quote("import subprocess; subprocess.Popen(['bash', '-c', 'sleep 4; echo ok > /tmp/m9'], "
                                 "stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)"),
     30, 'cat /tmp/m9'),
    ('setsid race, repeated: call returns at once', f'setsid bash -c "sleep 4; echo ok > /tmp/m10" {BG}', 30, 'cat /tmp/m10'),
]


def run_subprocess(cmd, timeout):
    """swegemma's subprocess sandbox: adk_eval_core execute_subprocess_command, minus env setup."""
    start = time.perf_counter()
    proc = subprocess.Popen(['/bin/bash', '-c', cmd], cwd='/workspace', env={'PATH': os.environ['PATH']},
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout)
        status = 'ok' if proc.returncode == 0 else 'error'
    except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError):
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        with contextlib.suppress(OSError):
            os.killpg(proc.pid, signal.SIGKILL)
        try:
            out, err = proc.communicate(timeout=1.0)
        except Exception:
            out, err = '', ''
        status = 'timeout'
    finally:
        with contextlib.suppress(OSError):
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        with contextlib.suppress(OSError):
            os.killpg(proc.pid, signal.SIGKILL)
    return status, round(time.perf_counter() - start, 2), (out + err).strip()


def make_docker_runner(container):
    def run(cmd, timeout):
        start = time.perf_counter()
        res = container.exec_run(cmd=['/bin/bash', '-c', f'timeout -k 5s {timeout} /bin/bash -c {shlex.quote(cmd)}'],
                                 stdout=True, stderr=True, demux=True)
        duration = time.perf_counter() - start
        timed_out = res.exit_code == 124 and duration >= max(0.0, timeout - 1.0)
        out = b''.join(x or b'' for x in res.output).decode('utf-8', 'replace').strip()
        return ('timeout' if timed_out else 'ok' if res.exit_code == 0 else 'error'), round(duration, 2), out
    return run


def run_cases(run):
    run(SETUP, 30)
    rows = []
    for name, cmd, timeout, check in CASES:
        status, secs, _ = run(cmd, timeout)
        time.sleep(6)
        _, _, seen = run(check + ' 2>/dev/null || echo MISSING', 30)
        rows.append(dict(case=name, call_status=status, call_seconds=secs, call_timeout=timeout,
                         job_finished='MISSING' not in seen, check_output=seen.replace('\n', ' | ')))
    return rows


def start_container(client, mounts=None):
    return client.containers.run('python:3.13-slim', command='sleep infinity', detach=True, network_mode='none',
                                 mem_limit='4g', cpu_period=100_000, cpu_quota=200_000, working_dir='/workspace',
                                 environment={'TEST_TMPDIR': '/tmp'}, volumes=mounts or {})


def main():
    mode = sys.argv[1]
    if mode == 'inner':
        print(json.dumps(run_cases(run_subprocess)))
        return
    import docker
    client = docker.from_env()
    here = os.path.dirname(os.path.abspath(__file__))
    container = start_container(client, {here: {'bind': '/check', 'mode': 'ro'}} if mode == 'subprocess' else None)
    try:
        if mode == 'docker':
            rows = run_cases(make_docker_runner(container))
        else:
            res = container.exec_run(['python', '-I', '/check/bg_job_check.py', 'inner'], demux=True)
            rows = json.loads(res.output[0].decode().strip().splitlines()[-1])
    finally:
        container.remove(force=True)
    print(f'## {mode} sandbox')
    print('| Case | Call status | Call seconds (timeout) | Job finished | Check output |')
    print('| :--- | :--- | ---: | :--- | :--- |')
    for r in rows:
        print(f"| {r['case']} | {r['call_status']} | {r['call_seconds']} ({r['call_timeout']}) | "
              f"{'yes' if r['job_finished'] else 'no'} | {r['check_output']} |")


if __name__ == '__main__':
    main()
