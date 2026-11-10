#!/bin/sh
# Push experiment 03 to Kaggle from this folder's files.
#
#   sh kaggle/push.sh inputs [message]   create or update bomera/g4dac-experiment-03-inputs
#                                         (bundles/ and dev-set-*.txt)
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
    cp kaggle/inputs/dataset-metadata.json "$stage/"
    if kaggle datasets status bomera/g4dac-experiment-03-inputs >/dev/null 2>&1; then
      kaggle datasets version -p "$stage" --dir-mode zip -m "${2:-update from experiments/experiment-03}"
    else
      kaggle datasets create -p "$stage" --dir-mode zip
    fi
    ;;
  run)
    arm=${2:?usage: sh kaggle/push.sh run ARM}
    [ -f "run-$arm.ipynb" ] || { echo "no run-$arm.ipynb; run python3 make_run_notebook.py $arm TASK_LIST" >&2; exit 2; }
    cp "run-$arm.ipynb" "$stage/"
    cp "kaggle/$arm/kernel-metadata.run.json" "$stage/kernel-metadata.json"
    kaggle kernels push -p "$stage"
    ;;
  submit)
    arm=${2:?usage: sh kaggle/push.sh submit ARM}
    [ -f "submit-$arm.ipynb" ] || { echo "no submit-$arm.ipynb; run python3 make_submit_notebook.py $arm" >&2; exit 2; }
    cp "submit-$arm.ipynb" "kaggle/submit-$arm/kernel-metadata.json" "$stage/"
    kaggle kernels push -p "$stage"
    ;;
  *)
    echo "usage: sh kaggle/push.sh inputs [message] | run ARM | submit ARM" >&2
    exit 2
    ;;
esac
