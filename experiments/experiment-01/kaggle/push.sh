#!/bin/sh
# Push experiment 01 to Kaggle from this folder's committed files.
#
#   sh kaggle/push.sh inputs    create or update bomera/g4dac-experiment-01-inputs (submission/ + dev-set lists)
#   sh kaggle/push.sh submit    push submit.ipynb (no GPU) as bomera/experiment-01-make-the-submission
#   sh kaggle/push.sh check     push run-local.ipynb with no GPU: sandbox check, no model
#   sh kaggle/push.sh run       push run-local.ipynb on L4x4: the agent run
#
# Run from experiments/experiment-01/. Each push stages copies in a temporary folder, so
# only the files named here are uploaded.
set -eu
cd "$(dirname "$0")/.."
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

case "${1:-}" in
  inputs)
    cp -R submission "$stage/submission"
    cp dev-set-*.txt "$stage/"
    cp kaggle/inputs/dataset-metadata.json "$stage/"
    if kaggle datasets status bomera/g4dac-experiment-01-inputs >/dev/null 2>&1; then
      kaggle datasets version -p "$stage" --dir-mode zip -m "${2:-update from experiments/experiment-01}"
    else
      kaggle datasets create -p "$stage" --dir-mode zip
    fi
    ;;
  submit)
    cp submit.ipynb kaggle/submit/kernel-metadata.json "$stage/"
    kaggle kernels push -p "$stage"
    ;;
  check|run)
    cp run-local.ipynb "$stage/"
    cp "kaggle/run-local/kernel-metadata.$1.json" "$stage/kernel-metadata.json"
    kaggle kernels push -p "$stage"
    ;;
  *)
    echo "usage: sh kaggle/push.sh inputs|submit|check|run" >&2
    exit 2
    ;;
esac
