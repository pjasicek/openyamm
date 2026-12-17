#!/usr/bin/env bash
# Poll (45 s bounded waits, up to 40 min) then download Meshy jobs of the Spider project. Usage: wait_jobs.sh <job> ...
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
T=$(cat "$R/n/token")
for j in "$@"; do
  for i in $(seq 1 55); do
    out=$("$M" --project "$R" --token "$T" poll --job "$j" --wait-seconds 45 2>&1 | tail -1)
    if echo "$out" | grep -q '"SUCCEEDED"\|"FAILED"\|"CANCELED"\|"EXPIRED"\|rror'; then break; fi
  done
  echo "$j $out" | cut -c1-300
  "$M" --project "$R" --token "$T" download --job "$j" 2>&1 | tail -3 | cut -c1-400
done
