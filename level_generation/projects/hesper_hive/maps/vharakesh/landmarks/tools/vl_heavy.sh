#!/usr/bin/env bash
# Lane V-L's heavy jobs: at most two at once across the lane and its forks, then a Hesper slot (tools/slot.sh).
#   tools/vl_heavy.sh <cap GB> <command...>
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
LOCKS=$REPO/output/hesper_hive/VL/locks
mkdir -p "$LOCKS"
while true; do
  for i in 1 2; do
    exec {fd}>"$LOCKS/heavy$i.lock"
    if flock -n "$fd"; then
      "$REPO/level_generation/projects/hesper_hive/tools/slot.sh" "$@"
      rc=$?
      flock -u "$fd"; exec {fd}>&-
      exit $rc
    fi
    exec {fd}>&-
  done
  sleep 1
done
