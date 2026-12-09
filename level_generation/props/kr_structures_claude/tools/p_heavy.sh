#!/usr/bin/env bash
# Lane P's own gate in front of Kore's heavy slots: at most two heavy jobs of lane P at once, whichever of lane P's
# workers starts them (P.md, the orchestrator's note of 2026-12-05: "at most two of yours at once"). It takes one of
# two lane gates (output/kore/P/locks/p_heavy_<n>.lock), then runs the job through Kore's heavy_slot.sh, which holds
# one of the three Kore slots and tools/heavy.sh's memory cap.
#
#   level_generation/props/kr_structures_claude/tools/p_heavy.sh <cap GB> <command...>
#   caps: Blender 16, oymap build 8, game or scenario run 6
#
# Stint 3: the sub-workers (jobs started from kr_kit_claude or kr_items_claude, or P_GATE=1) share gate 1; gate 2 is
# the main worker's (structures, set pieces, the test field's builds and captures), so a long batch never starves it.
# Waiting jobs queue first come first served on a queue lock for their gates (as heavy_slot.sh): only the head of the
# queue looks for a free gate, so a worker's next job cannot jump ahead of another worker's waiting one.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
locks="$repo/output/kore/P/locks"
mkdir -p "$locks"
if [[ $# -lt 2 || ! "$1" =~ ^[0-9]+$ ]]; then
    echo "usage: p_heavy.sh <cap GB> <command...>" >&2
    exit 2
fi
gates="1 2"
case "${P_GATE:-}${PWD}" in
    1*|*kr_kit_claude*|*kr_items_claude*) gates="1" ;;
    2*) gates="2" ;;
esac
exec {queue}>"$locks/p_queue_${gates// /_}.lock"
if ! flock -n "$queue"; then
    echo "p_heavy: queued behind other waiting lane-P jobs ($(date +%H:%M:%S))" >&2
    flock "$queue"
fi
gate=0
announced=0
while (( gate == 0 )); do
    for i in $gates; do
        exec {fd}>"$locks/p_heavy_$i.lock"
        if flock -n "$fd"; then
            gate=$i
            break
        fi
        exec {fd}>&-
    done
    if (( gate == 0 )); then
        if (( announced == 0 )); then
            echo "p_heavy: first in line for gate(s) $gates ($(cat "$locks"/p_heavy_*.who 2>/dev/null | tr '\n' ';'))" >&2
            announced=1
        fi
        sleep 5
    fi
done
flock -u "$queue"
exec {queue}>&-
printf '%s pid %s: %s\n' "$(date -Is)" "$$" "$*" > "$locks/p_heavy_$gate.who"
"$repo/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh" "$@"
rc=$?
: > "$locks/p_heavy_$gate.who"
flock -u "$fd"
exec {fd}>&-
exit "$rc"
