#!/usr/bin/env bash
# Poll the named provider job and download its finished files.
set -euo pipefail
project=$1
job=$2
for attempt in {1..200}; do
  if status=$(tools/run_creature_meshy.sh --project "$project" poll --job "$job" --wait-seconds 45 2>&1); then
    case "$status" in
      *SUCCEEDED*) exec tools/run_creature_meshy.sh --project "$project" download --job "$job";;
      *FAILED*|*CANCELED*|*EXPIRED*) echo "$job ended without a result" >&2; exit 1;;
    esac
  elif [[ $status == *'Another creature operation'* ]]; then
    sleep 20
  else
    echo "$status" >&2
    exit 1
  fi
done
echo "Timed out waiting for $job" >&2
exit 2
