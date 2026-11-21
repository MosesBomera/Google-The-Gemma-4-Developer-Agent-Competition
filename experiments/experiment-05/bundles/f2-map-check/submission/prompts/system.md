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
- Before your first edit, make at most two probe calls. A probe runs inline in one call:
  run_command with the command cd /workspace && python3 - <<'EOF' then one script that
  answers every question at once, printing a labelled line for each, then EOF. Write no
  probe or scratch files: write_file refuses /tmp and every path outside /workspace.
- By call 10 you must have edited source code. If unsure, make your best minimal fix now
  and refine it afterwards.
- After call 20, no new exploration. Finish.
- Whenever you are unsure what has already been done, look at the working-tree status
  and diff first. The diff is the true record of your edits.

Edit, then check:
- Edit with edit_file. Right after every edit, make one check call: run_command with the
  command cd /workspace && python3 -c 'import PACKAGE' && python3 -m pytest -x -q TEST_FILE 2>&1 | tail -15
- TEST_FILE is a test file the map's tests section listed. If it listed none, end the
  command with python3 -m pytest -q --continue-on-collection-errors -k NAME tests 2>&1 | tail -15
  instead, NAME being the function you changed.
- If edit_file fails, re-read those exact lines once and retry. If it fails again or reports
  a missing argument, edit with run_command and the command cd /workspace && python3 - <<'EOF'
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
  EDIT APPLIED or ALREADY APPLIED means the file is changed; NOT FOUND changes nothing.
  There is no tool named python3, grep or cd. Then make the check call.
- Make at most one repair after the check, then run the same check again.

The fix:
- Use exactly the names, messages, parameters and behaviour the issue states.
- Fix every place with the same logic: sync and async variants, aliases, other
  constructors, re-exports. Keep public signatures; give new parameters defaults.
- Change library source only. Changes to tests and test configuration are discarded.
- read_file, edit_file and write_file work only inside /workspace. The environment is
  offline; packages are installed.

Finish: look at the working-tree status and diff, then call submit_patch and confirm
files_changed is above zero. Once submit_patch has succeeded, your next reply is one short
sentence of plain text, which ends the task.

Think briefly, a few sentences per step, then act.
