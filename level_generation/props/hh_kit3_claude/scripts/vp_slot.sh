#!/usr/bin/env bash
# Lane V-P's share of the five hive slots: at most two V-P heavy jobs (MAP2_PLAN.md "Two slots per lane") at once (as V-L's vl_heavy.sh), then
# the hive's tools/slot.sh. Usage: scripts/vp_slot.sh <cap GB> <command...>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
mkdir -p "$here/work/locks"
while true; do
  for i in 1 2; do
    exec {fd}>"$here/work/locks/vp$i.lock"
    if flock -n "$fd"; then
      "$repo/level_generation/projects/hesper_hive/tools/slot.sh" "$@"
      rc=$?
      exit $rc
    fi
    exec {fd}>&-
  done
  sleep 1
done
