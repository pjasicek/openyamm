#!/usr/bin/env bash
# wave_heavy.sh <lead g|h|i|j> <cap GB> <command...>: every heavy job of the leads G to J (Blender, bakes, game). At most three at once per lead.
# Tries the bench server first (on_server.sh), then this PC (heavy3.sh). LOCAL=1 in front: only this PC (the game, GPU work, over 30 minutes).
# A script started through it may call it again: the inner call takes no second place. Exit code of the job.
set -u
[ $# -ge 3 ] || { echo "usage: wave_heavy.sh g|h|i|j <cap GB> <command...>" >&2; exit 2; }
D="$(cd "$(dirname "$0")" && pwd)"; W=$1; G=$2; shift 2
case $W in g|h|i|j) ;; *) echo "unknown lead: $W" >&2; exit 2 ;; esac
[ -z "${WAVE_HEAVY:-}" ] || exec "$@"
while true; do
    for s in 1 2 3; do
        exec {fd}>"$D/locks/wave_$W$s.lock"
        if flock -n "$fd"; then
            r=75
            if [ -z "${LOCAL:-}" ]; then CAP="$G" "$D/on_server.sh" env WAVE_HEAVY=1 "$@" {fd}>&-; r=$?; fi
            if [ "$r" = 75 ]; then WAVE_HEAVY=1 "$D/heavy3.sh" "$G" "$@" {fd}>&-; r=$?; fi
            exit "$r"
        fi
        exec {fd}>&-
    done
    sleep 3
done
