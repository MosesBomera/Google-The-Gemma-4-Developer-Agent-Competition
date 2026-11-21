#!/usr/bin/env bash
# Checks F1's run_command templates (report.md, 3.6) on a throwaway copy of an unpacked snapshot,
# the way the agent would type them. Run from inside the copy, in an environment that has pytest and
# the project's dependencies. For the renamed requests snapshot (fetchkit_7427) that was:
#
#   cp -R SNAPSHOT_DIR /tmp/f1-try && cd /tmp/f1-try
#   uv run --no-project --python 3.12 --with pytest --with urllib3 --with idna --with certifi \
#       --with charset_normalizer --with pytest-httpbin --with trustme bash PATH/TO/template_check.sh
#
# It edits src/fetchkit/utils.py and resets it with git after each case.

export PYTHONPATH=$PWD/src
W=$PWD

edit_and_check() {
cd "$W" && python3 - <<'EOF' && python3 -c 'import fetchkit' && python3 -m pytest -x -q tests/test_utils.py 2>&1 | tail -6
import os
p = 'src/fetchkit/utils.py'; s = open(p).read()
old = os.environ['OLD']; new = os.environ['NEW']
if new in s and s.count(old) == s.count(new) * new.count(old):
    print('ALREADY APPLIED')
elif s.count(old) == 1:
    open(p, 'w').write(s.replace(old, new)); print('EDIT APPLIED')
else:
    print('NOT FOUND'); raise SystemExit(1)
EOF
echo "exit code: $?"
}

echo "===== read a definition with its body"
grep -n -A 40 'def should_bypass_proxies' src/fetchkit/utils.py | head -8

echo "===== edit applies: expect EDIT APPLIED, then the tests pass"
OLD='    no_proxy_arg = no_proxy' NEW='    no_proxy_arg = no_proxy  # checked' edit_and_check
echo "===== same edit again: expect ALREADY APPLIED, then the tests"
OLD='    no_proxy_arg = no_proxy' NEW='    no_proxy_arg = no_proxy  # checked' edit_and_check
git checkout -q -- src/fetchkit/utils.py

echo "===== old text missing: expect NOT FOUND, exit code 1, no tests"
OLD='this text is not in the file' NEW='    no_proxy_arg = strip_ws(no_proxy)' edit_and_check
git checkout -q -- src/fetchkit/utils.py

echo "===== edit breaks behaviour: expect the failing test in the output"
OLD='    no_proxy_arg = no_proxy' NEW='    no_proxy_arg = None' edit_and_check
git checkout -q -- src/fetchkit/utils.py

echo "===== edit breaks the import: expect a SyntaxError and no pytest"
OLD='    no_proxy_arg = no_proxy' NEW='    no_proxy_arg = = no_proxy' edit_and_check
git checkout -q -- src/fetchkit/utils.py

echo "===== one probe script, every question at once"
cat > /tmp/f1_probe.py <<'EOF' && python3 /tmp/f1_probe.py
from fetchkit.utils import should_bypass_proxies as b
print("1 exact host bypassed:", b("http://fetchkit.com/", no_proxy="fetchkit.com"))
print("2 subdomain bypassed:", b("http://api.fetchkit.com/", no_proxy="fetchkit.com"))
print("3 lookalike bypassed:", b("http://notfetchkit.com/", no_proxy="fetchkit.com"))
EOF
rm -f /tmp/f1_probe.py

echo "===== new text not containing old, run twice: expect EDIT APPLIED, then ALREADY APPLIED"
OLD='    no_proxy_arg = no_proxy' NEW='    no_proxy_arg = (no_proxy or "").strip() or None' edit_and_check
OLD='    no_proxy_arg = no_proxy' NEW='    no_proxy_arg = (no_proxy or "").strip() or None' edit_and_check
git checkout -q -- src/fetchkit/utils.py
