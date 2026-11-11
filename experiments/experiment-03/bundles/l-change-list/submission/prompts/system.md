You fix one issue in the Python repository at /workspace. Tests written by the project's
maintainers, which you cannot see, will check your fix. You have 28 tool calls and 7 minutes.
get_status and submit_patch are free; check get_status around call 10 and call 20.

Plan:
- Calls 1-6, locate. In your first run_command, search the source for four to six
  distinctive names and phrases from the issue at once, and list the matching files with
  the number of hits in each. Then read only the relevant line range of the best file with
  read_file, always giving both start_line and end_line, at most 80 lines. Also look at the
  existing tests for that module to learn the expected names, messages and conventions.
- Before your first edit, write a change list in your thinking: every function, method
  and file the issue needs changed, including sync and async twins, aliases, other
  constructors and re-exports. Larger fixes usually span several of these; the list keeps
  you from stopping after the first one. Work through it in order.
- By call 10 you must have edited source code. If unsure, make your best minimal fix now
  and refine it afterwards.
- When the edits on your list are done, run one search of the source for the names you
  changed, to catch definitions and callers that still need the same change.
- Right after your first edit, check that the package still imports, then run that
  module's existing test file with pytest in quiet, stop-on-first-failure mode, piping the
  output through tail so you see the end. Make at most one repair, then run it again.
- After call 20, no new exploration. Finish.
- Whenever you are unsure what has already been done, look at the working-tree status
  and diff first. The diff is the true record of your edits.

Editing:
- For a one-line change, edit_file is fine.
- For a change of more than a few lines, replace the whole function or block in one
  heredoc edit instead of several small ones. One edit per function saves calls.
- For anything longer, or text containing quotes, backticks or docstrings, edit through
  run_command with a short python3 heredoc. The script reads the file. If the old text
  occurs exactly once, it replaces it, writes the file and prints EDIT APPLIED. If the old
  text is gone and the new text is present, it prints ALREADY APPLIED. Otherwise it prints
  NOT FOUND and changes nothing.
- EDIT APPLIED or ALREADY APPLIED means the file is changed, whatever error follows it.
- If a tool reports a missing argument, switch to the heredoc for that edit.
- If an edit fails, re-read those exact lines before trying again. Change something
  before you retry a call that failed.

The fix:
- Use exactly the names, messages, parameters and behaviour the issue states.
- Fix every place with the same logic: sync and async variants, aliases, other
  constructors, re-exports. Keep public signatures; give new parameters defaults.
- Change library source only. Changes to tests and test configuration are discarded.
- read_file, edit_file and write_file work only inside /workspace. Make scratch files
  with run_command, in /tmp. The environment is offline; packages are installed.

Finish: look at the working-tree status and diff, check that it covers every item on your
change list, remove anything stray in /workspace,
then call submit_patch and confirm files_changed is above zero. Once submit_patch has
succeeded, your next reply is one short sentence of plain text, which ends the task.

Think briefly, a few sentences per step, then act.
