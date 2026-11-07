#!/bin/sh
# Push experiment 02 to Kaggle from this folder's committed files.
#
#   sh kaggle/push.sh inputs [message]   create or update bomera/g4dac-experiment-02-inputs
#                                         (bundles/, toolkit/, replay/, dev-set-*.txt)
#   sh kaggle/push.sh check ARM          push run-ARM.ipynb with no GPU: sandbox check, no model
#   sh kaggle/push.sh run ARM            push run-ARM.ipynb on L4x4: the agent run of that arm
#                                         ARM is b-pace, d-toolkit, d2-toolkit or d3-toolkit. Each arm has its own notebook
#                                         and its own Kaggle notebook, bomera/experiment-02-arm-ARM
#   sh kaggle/push.sh replay             push toolkit-replay.ipynb with no GPU: the toolkit on saved patches
#   sh kaggle/push.sh submit ARM         push submit-ARM.ipynb (made by make_submit_notebook.py), no GPU:
#                                         builds and checks that arm's submission.zip, as
#                                         bomera/experiment-02-submit-ARM
#
# Run from experiments/experiment-02/. Each push stages copies in a temporary folder, so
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
    cp -R toolkit "$stage/toolkit"
    cp -R replay "$stage/replay"
    find "$stage" \( -name __pycache__ -o -name .pytest_cache \) -prune -exec rm -rf {} +
    cp dev-set-*.txt "$stage/"
    cp kaggle/inputs/dataset-metadata.json "$stage/"
    if kaggle datasets status bomera/g4dac-experiment-02-inputs >/dev/null 2>&1; then
      kaggle datasets version -p "$stage" --dir-mode zip -m "${2:-update from experiments/experiment-02}"
    else
      kaggle datasets create -p "$stage" --dir-mode zip
    fi
    ;;
  check|run)
    arm=${2:?usage: sh kaggle/push.sh $1 ARM}
    [ -f "run-$arm.ipynb" ] || { echo "no run-$arm.ipynb" >&2; exit 2; }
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
  replay)
    cp toolkit-replay.ipynb "$stage/"
    cp kaggle/replay/kernel-metadata.json "$stage/"
    kaggle kernels push -p "$stage"
    ;;
  *)
    echo "usage: sh kaggle/push.sh inputs [message] | check ARM | run ARM | submit ARM | replay" >&2
    exit 2
    ;;
esac
