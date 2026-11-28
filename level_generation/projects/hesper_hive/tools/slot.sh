#!/usr/bin/env bash
# Run a heavy job in one of five shared Hesper-hive slots, through tools/heavy.sh.
#   tools/slot.sh <cap GB> <command...>
# Waits until a slot is free; the slot is released when the job ends (flock on the open fd).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
LOCKS="$REPO/output/hesper_hive/locks"
mkdir -p "$LOCKS"
cap="$1"; shift
# Queue for admission so a succession of short jobs cannot starve an older waiter.
exec {queue}>"$LOCKS/admission.lock"
flock "$queue"
while true; do
  for i in 1 2 3 4 5; do
    exec {fd}>"$LOCKS/slot$i.lock"
    if flock -n "$fd"; then
      flock -u "$queue"; exec {queue}>&-
      echo "[slot] slot$i: ${1##*/}" >&2
      "$REPO/tools/heavy.sh" "$cap" "$@"
      rc=$?
      flock -u "$fd"; exec {fd}>&-
      exit $rc
    fi
    exec {fd}>&-
  done
  sleep 0.5
done
