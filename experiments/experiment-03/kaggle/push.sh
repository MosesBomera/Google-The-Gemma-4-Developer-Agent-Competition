#!/bin/sh
# Push experiment 03 to Kaggle from this folder's files.
#
#   sh kaggle/push.sh inputs [message]   create or update bomera/g4dac-experiment-03-inputs
#                                         (bundles/, dev-set-*.txt and, if built, disguised/)
#   sh kaggle/push.sh check ARM          push run-ARM.ipynb with no GPU: check mode grades the no-op and
#                                         reference patches of every task, no model
#   sh kaggle/push.sh run ARM            push run-ARM.ipynb (made by make_run_notebook.py) on L4x4:
#                                         the agent run of that arm, as bomera/experiment-03-arm-ARM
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
  inputs)
    mkdir -p "$stage/bundles"
    for arm in bundles/*/; do
      arm=$(basename "$arm")
      mkdir -p "$stage/bundles/$arm"
      cp -R "bundles/$arm/submission" "$stage/bundles/$arm/submission"
    done
    find "$stage" \( -name __pycache__ -o -name .pytest_cache \) -prune -exec rm -rf {} +
    cp dev-set-*.txt "$stage/"
    # The disguised set (tools/disguise_all.py), read by run notebooks made from a dev-set-disguised list.
    if [ -f disguised/disguised-tasks.jsonl ]; then
      mkdir -p "$stage/disguised"
      cp disguised/disguised-tasks.jsonl "$stage/disguised/"
      cp -R disguised/snapshots "$stage/disguised/snapshots"
    fi
    cp kaggle/inputs/dataset-metadata.json "$stage/"
    if kaggle datasets status bomera/g4dac-experiment-03-inputs >/dev/null 2>&1; then
      kaggle datasets version -p "$stage" --dir-mode zip -m "${2:-update from experiments/experiment-03}"
    else
      kaggle datasets create -p "$stage" --dir-mode zip
    fi
    ;;
  check|run)
    arm=${2:?usage: sh kaggle/push.sh $1 ARM}
    [ -f "run-$arm.ipynb" ] || { echo "no run-$arm.ipynb; run python3 make_run_notebook.py ARM TASK_LIST" >&2; exit 2; }
    cp "run-$arm.ipynb" "$stage/"
    cp "kaggle/$arm/kernel-metadata.$1.json" "$stage/kernel-metadata.json"
    kaggle kernels push -p "$stage"
    ;;
  submit)
    arm=${2:?usage: sh kaggle/push.sh submit ARM}
    [ -f "submit-$arm.ipynb" ] || { echo "no submit-$arm.ipynb; run python3 make_submit_notebook.py $arm" >&2; exit 2; }
    cp "submit-$arm.ipynb" "kaggle/submit-$arm/kernel-metadata.json" "$stage/"
    kaggle kernels push -p "$stage"
    ;;
  *)
    echo "usage: sh kaggle/push.sh inputs [message] | check ARM | run ARM | submit ARM" >&2
    exit 2
    ;;
esac
