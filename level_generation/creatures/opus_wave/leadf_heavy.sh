#!/usr/bin/env bash
# leadf_heavy.sh <model> <cap GB> <command...>: every heavy job of lead F's workers (Blender, bakes, game). One job per model and at most three
# of the five models at once (user, 2026-12-26). Tries the bench server first (on_server.sh, with CAP=<cap GB>), then this PC (heavy3.sh).
#   LOCAL=1 leadf_heavy.sh ...   only this PC: the game, anything that needs /tmp, a GPU or more than 30 minutes
# <cap GB>: Blender 6, bake 8 to 12, game 6. Exit code of the job.
set -u
D="$(cd "$(dirname "$0")" && pwd)"; M=$1; CAP_GB=$2; shift 2
case $M in rob_wraith|mm6_mer1|mm7_m470|mm7_m430|mm7_m438|mm8_m440) ;; *) echo "not one of lead F's models: $M" >&2; exit 2 ;; esac
exec {own}>"$D/locks/leadf_$M.lock"; flock "$own"
while true; do
    for s in 1 2 3; do
        exec {fd}>"$D/locks/leadf_slot$s.lock"
        if flock -n "$fd"; then
            status=75
            if [ -z "${LOCAL:-}" ]; then CAP=$CAP_GB "$D/on_server.sh" "$@" {fd}>&- {own}>&-; status=$?; fi
            if [ "$status" = 75 ]; then "$D/heavy3.sh" "$CAP_GB" "$@" {fd}>&- {own}>&-; status=$?; fi
            exit "$status"
        fi
        exec {fd}>&-
    done
    sleep 3
done
