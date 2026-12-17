#!/usr/bin/env bash
# Poll (45 s bounded waits, up to 40 min) then download Meshy jobs of this project. Usage: scripts/wait_jobs.sh <job> ...
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
for j in "$@"; do
  for i in $(seq 1 55); do
    out=$("$M" --project "$here" --token "$(cat "$here/work/token")" poll --job "$j" --wait-seconds 45 2>&1 | tail -1)
    if echo "$out" | grep -q '"SUCCEEDED"\|"FAILED"\|"CANCELED"\|"EXPIRED"\|rror'; then break; fi
  done
  echo "$j $out" | cut -c1-300
  "$M" --project "$here" --token "$(cat "$here/work/token")" download --job "$j" 2>&1 | tail -3 | cut -c1-400
done
