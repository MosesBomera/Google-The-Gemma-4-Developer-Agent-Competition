#!/bin/sh
# Push experiment 03 notebooks to Kaggle from this folder's files.
#
#   sh kaggle/push.sh submit ARM         push submit-ARM.ipynb (made by make_submit_notebook.py), no GPU:
#                                         builds and checks that arm's submission.zip, as
#                                         bomera/experiment-03-submit-ARM
#
# Run from experiments/experiment-03/. Each push stages copies in a temporary folder, so
# only the files named here are uploaded.
set -eu
cd "$(dirname "$0")/.."
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

case "${1:-}" in
  submit)
    arm=${2:?usage: sh kaggle/push.sh submit ARM}
    [ -f "submit-$arm.ipynb" ] || { echo "no submit-$arm.ipynb; run python3 make_submit_notebook.py $arm" >&2; exit 2; }
    cp "submit-$arm.ipynb" "kaggle/submit-$arm/kernel-metadata.json" "$stage/"
    kaggle kernels push -p "$stage"
    ;;
  *)
    echo "usage: sh kaggle/push.sh submit ARM" >&2
    exit 2
    ;;
esac
