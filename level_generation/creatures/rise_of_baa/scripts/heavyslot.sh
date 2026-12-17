#!/usr/bin/env bash
# Rise of Baa asset run: at most three of the eight lanes run heavy jobs (Blender, MeshLab, game runs) at once.
#   level_generation/creatures/rise_of_baa/scripts/heavyslot.sh <cap GB> <command...>
# Takes one of three slot locks, then runs tools/heavy.sh <cap GB> <command...> (which also waits for free memory).
# HEAVYSLOT_PRIO=1 marks a priority job (fixes the user is waiting for): while one waits, ordinary jobs do not take a
# free slot, so the priority job gets the next one. Waiting priority jobs leave a marker locks/prio/<pid>; markers of
# dead processes are ignored.
repo=/home/pjasicek/github/OpenYAMM
dir=$repo/level_generation/creatures/rise_of_baa/locks
prio_dir=$dir/prio
mkdir -p "$dir" "$prio_dir"

prio_marker=""
if [ "${HEAVYSLOT_PRIO:-0}" = "1" ]; then
    prio_marker=$prio_dir/$$
    touch "$prio_marker"
    trap 'rm -f "$prio_marker"' EXIT INT TERM HUP
fi

prio_waiting() {
    local f pid
    for f in "$prio_dir"/*; do
        [ -e "$f" ] || continue
        pid=${f##*/}
        if kill -0 "$pid" 2>/dev/null; then
            return 0
        fi
    done
    return 1
}

# Let only the first ordinary waiter compete for slots. Independent pollers used to
# overtake older jobs indefinitely. A priority job must still bypass this queue.
if [ -z "$prio_marker" ]; then
    exec {queue}>"$dir/ordinary.queue" || exit 1
    flock -x "$queue" || exit 1
fi

while true; do
    if [ -n "$prio_marker" ] || ! prio_waiting; then
        for i in 1 2 3; do
            exec {fd}>"$dir/slot$i.lock"
            if flock -n "$fd"; then
                if [ -n "$prio_marker" ]; then
                    rm -f "$prio_marker"
                else
                    exec {queue}>&-
                fi
                "$repo/tools/heavy.sh" "$@"
                rc=$?
                exec {fd}>&-
                exit $rc
            fi
            exec {fd}>&-
        done
    fi
    sleep 15
done
