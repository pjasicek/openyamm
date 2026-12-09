#!/usr/bin/env bash
# Kore's three heavy slots (PLAN.md rule 3, AGENTS.md "Heavy jobs and memory"): every Kore lane runs every heavy job
# (C++ build, Blender bake or batch, oymap build, lighting bake, game run, scenario run) through this script. It holds
# one of three slot locks for the job's whole life, so at most three Kore heavy jobs run at once, and runs the job
# through tools/heavy.sh with its memory cap inside the slot.
#
#   level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh <cap GB> <command...>
#   caps: C++ build 24 (-j16), Blender 16, oymap build 8, lighting bake 12, game or scenario run 6
#
# Waiting jobs queue on output/kore/locks/heavy_queue.lock: only the head of the queue looks for a free slot, so a
# job that has waited longest gets the next slot (2026-12-05: lane C's job waited an hour while newer jobs won).
# Never hold a slot while waiting on another lane.
# The body is one brace group, so bash parses all of it before running: editing this file while jobs run cannot
# change what a running copy does. Still, replace it by writing a new file and renaming it over this one.
set -uo pipefail
{
repo=/home/pjasicek/github/OpenYAMM
locks="$repo/output/kore/locks"
mkdir -p "$locks"
if [[ $# -lt 2 || ! "$1" =~ ^[0-9]+$ ]]; then
    echo "usage: heavy_slot.sh <cap GB> <command...>" >&2
    exit 2
fi
cap=$1
shift
exec {queue}>"$locks/heavy_queue.lock"
if ! flock -n "$queue"; then
    echo "heavy_slot: queued behind other waiting jobs ($(date +%H:%M:%S))" >&2
    flock "$queue"
fi
announced=0
slot=0
while (( slot == 0 )); do
    for i in 1 2 3; do
        exec {fd}>"$locks/heavy_slot_$i.lock"
        if flock -n "$fd"; then
            slot=$i
            break
        fi
        exec {fd}>&-
    done
    if (( slot == 0 )); then
        if (( announced == 0 )); then
            echo "heavy_slot: all three slots busy; first in line ($(cat "$locks"/heavy_slot_*.who 2>/dev/null | tr '\n' ';'))" >&2
            announced=1
        fi
        sleep 5
    fi
done
flock -u "$queue"
exec {queue}>&-
echo "heavy_slot: slot $slot ($(date +%H:%M:%S)): $*" >&2
printf '%s pid %s lane-cwd %s: %s\n' "$(date -Is)" "$$" "$PWD" "$*" > "$locks/heavy_slot_$slot.who"
"$repo/tools/heavy.sh" "$cap" "$@"
rc=$?
: > "$locks/heavy_slot_$slot.who"
flock -u "$fd"
exec {fd}>&-
exit "$rc"
}
