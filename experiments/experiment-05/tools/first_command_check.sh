#!/usr/bin/env bash
# Runs idea 1's first command (report.md, section 3) on an unpacked repository snapshot,
# so its output can be read and its size checked against run_command's 5,000-character limit.
#   bash tools/first_command_check.sh REPO_DIR 'NAME1|NAME2|NAME3'
cd "$1" || exit 1; P="$2"
echo '## files by hits'; grep -rIcE $P --include='*.py' . | grep -v ':0$' | sort -t: -k2 -nr | head -10; echo '## source'; grep -rInE $P --include='*.py' . | grep -vE '(^|/)tests?/' | cut -c1-140 | head -12; echo '## tests'; grep -rInE $P --include='test_*.py' . | cut -c1-140 | head -10
