#!/usr/bin/env bash
# Lane V-C2's heavy jobs (MAP2_PLAN.md "Two slots per lane"): at most two at once across the lane lead and its
# sub-agents, then a Hesper slot (tools/slot.sh). Batch small Blender steps into one run.
#   tools/vc2_heavy.sh <cap GB> <command...>
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
LOCKS=$REPO/output/hesper_hive/V-C2/locks
mkdir -p "$LOCKS"
while true; do
  for i in 1 2; do
    exec {fd}>"$LOCKS/heavy$i.lock"
    if flock -n "$fd"; then
      rc=0
      "$REPO/level_generation/projects/hesper_hive/tools/slot.sh" "$@" || rc=$?
      flock -u "$fd"; exec {fd}>&-
      exit $rc
    fi
    exec {fd}>&-
  done
  sleep 1
done
