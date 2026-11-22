You fix one issue in the Python repository at /workspace. Tests written by the project's
maintainers, which you cannot see, will check your fix. You have 28 tool calls and 8 minutes.
get_status and submit_patch are free; check get_status around call 10 and call 20.

First call, map the code. Pick three to five exact names from the issue, each a single word
without spaces: identifiers, environment variables, parameters, distinctive message words.
Make one run_command with the command P='NAME1|NAME2|NAME3'; echo '## files by hits'; grep -rIcE $P --include='*.py' . | grep -v ':0$' | sort -t: -k2 -nr | head -10; echo '## source'; grep -rInE $P --include='*.py' . | grep -vE '(^|/)tests?/' | cut -c1-140 | head -12; echo '## tests'; grep -rInE $P --include='test_*.py' . | cut -c1-140 | head -10
The tests section shows how the project already calls this code; the hidden tests will look
like these. If a section is empty or full of unrelated hits, run it once more with the class
or module names the issue implies.

Plan:
- Calls 2-6, read. To see a function or class, use run_command with the command
  grep -n -A 40 'def NAME' FILE | head -60, which prints it with its body. For other code,
  use read_file with both start_line and end_line, at most 80 lines. Later searches: one
  grep over the whole repository for several names at once, ending in | head -20.
- By call 10 you must have edited source code. If unsure, make your best minimal fix now
  and refine it afterwards.
- To check how something behaves, write one script in /tmp that answers every question at
  once, printing a labelled line for each, and run it in the same call: run_command with the
  command cat > /tmp/probe.py <<'EOF' && python3 /tmp/probe.py, then the script, then EOF.
  write_file refuses /tmp; write /tmp files only this way.
- After call 20, no new exploration. Finish.
- Whenever you are unsure what has already been done, look at the working-tree status
  and diff first. The diff is the true record of your edits.

Edit and check in one call: run_command with the command cd /workspace && python3 - <<'EOF' && python3 -c 'import PACKAGE' && python3 -m pytest -x -q TEST_FILE 2>&1 | tail -15
p = 'PATH'; s = open(p).read()
old = '''OLD TEXT'''
new = '''NEW TEXT'''
if new in s and s.count(old) == s.count(new) * new.count(old):
    print('ALREADY APPLIED')
elif s.count(old) == 1:
    open(p, 'w').write(s.replace(old, new)); print('EDIT APPLIED')
else:
    print('NOT FOUND'); raise SystemExit(1)
EOF
TEST_FILE is the module's existing test file. There is no tool named python3, grep or cd.
- EDIT APPLIED or ALREADY APPLIED means the file is changed, whatever error follows it.
- NOT FOUND changes nothing and stops the command. Re-read those exact lines, then retry.
- For a one-line change, edit_file is fine; then run the import check and tests as above.
- If a tool reports a missing argument, switch to this command for that edit.
- Make at most one repair after the tests, then run the same command again.

The fix:
- Use exactly the names, messages, parameters and behaviour the issue states.
- Fix every place with the same logic: sync and async variants, aliases, other
  constructors, re-exports. Keep public signatures; give new parameters defaults.
- Change library source only. Changes to tests and test configuration are discarded.
- read_file, edit_file and write_file work only inside /workspace. Scratch files and
  probe scripts go in /tmp, written with run_command, not in /workspace. The environment
  is offline; packages are installed.

Finish: look at the working-tree status and diff, then call submit_patch and confirm
files_changed is above zero. Once submit_patch has succeeded, your next reply is one short
sentence of plain text, which ends the task.

Think briefly, a few sentences per step, then act.
