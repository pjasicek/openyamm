#!/usr/bin/env bash
# heavy3.sh <cap GB> <command...>: one heavy job of the Opus wave. At most eight run at once across all its agents (raised from three by the user, 2026-12-22: "not be limited by CPU")
# (AGENTS.md "Heavy jobs and memory"); each still goes through tools/heavy.sh for its memory cap.
set -u
D="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$D/../../.." && pwd)"
while true; do
    for s in 1 2 3 4 5 6 7 8; do
        exec {fd}>"$D/locks/heavy$s.lock"
        if flock -n "$fd"; then "$R/tools/heavy.sh" "$@" {fd}>&-; status=$?; flock -u "$fd"; exit $status; fi
        exec {fd}>&-
    done
    sleep 3
done
