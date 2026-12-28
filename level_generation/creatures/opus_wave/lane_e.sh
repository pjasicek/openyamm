#!/usr/bin/env bash
# lane_e.sh server|local <cap GB> <command...>: the only way lead E's five workers start a heavy job; at most three run at once (user, 2026-12-26).
#   server: on the bench server (on_server.sh), and here through heavy3.sh when the server is busy or the job outgrew it (exit 75). local: here (game runs, bakes that need the GPU or /tmp).
# A script started through it may call it again: the inner call takes no second place.
set -u
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave
[ $# -ge 3 ] || { echo "usage: lane_e.sh server|local <cap GB> <command...>" >&2; exit 2; }
M="$1" G="$2"; shift 2
[ -z "${LANE_E:-}" ] || exec "$@"
while true; do
    for s in 1 2 3; do
        exec {fd}>"$D/locks/lane_e$s.lock"
        if flock -n "$fd"; then
            r=75
            if [ "$M" = server ]; then CAP="$G" "$D/on_server.sh" env LANE_E=1 "$@" {fd}>&-; r=$?; fi
            if [ "$r" = 75 ]; then LANE_E=1 "$D/heavy3.sh" "$G" "$@" {fd}>&-; r=$?; fi
            exit "$r"
        fi
        exec {fd}>&-
    done
    sleep 3
done
