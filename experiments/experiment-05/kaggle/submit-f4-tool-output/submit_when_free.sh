#!/bin/sh
# Submit F4 (bomera/experiment-05-submit-f4-tool-output v1, zip sha256 4735ec80d993) as soon as
# run C (ref 58651464) is no longer PENDING. Kaggle allows one pending submission per team.
C=gemma-4-developer-agent
while :; do
  row=$(kaggle competitions submissions $C 2>&1 | grep 58651464)
  case "$row" in
    *PENDING*) sleep 600 ;;
    "") echo "$(date -u +%FT%TZ) could not read run C's row; retrying"; sleep 600 ;;
    *) echo "$(date -u +%FT%TZ) run C: $row"
       kaggle competitions submit $C -k bomera/experiment-05-submit-f4-tool-output -v 1 -f submission.zip \
         -m "exp05 f4-tool-output sha256:4735ec80d993" 2>&1
       kaggle competitions submissions $C 2>&1 | head -4
       exit 0 ;;
  esac
done
