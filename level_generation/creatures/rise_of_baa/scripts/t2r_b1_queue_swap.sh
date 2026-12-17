#!/usr/bin/env bash
# T -> R phase, lane B1: stop the running prep queue (t2r_b1_prep_queue.sh, PID given) when its log reaches a family
# that must not be prepared now (its mesh changes first: the monk's face graft, the djinn's beard), then start a new
# queue with the remaining families. Only the queue PID and its own descendants are stopped, each checked by its
# command line first (prep queue, its uv/ao/head steps, heavyslot, Blender runs, sleep).
# Usage: t2r_b1_queue_swap.sh <queue pid> <stop at family> <log> "<new families>"
set -uo pipefail
Q=$1; STOP=$2; LOG=$3; NEW=$4
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
ps -o cmd= -p "$Q" | grep -q t2r_b1_prep_queue.sh || { echo "PID $Q is not the prep queue"; exit 1; }
until grep -q "^######## $STOP " "$LOG"; do
    ps -p "$Q" > /dev/null || { echo "queue ended before $STOP"; break; }
    sleep 10
done
desc() { for c in $(ps -o pid= --ppid "$1"); do echo "$c"; desc "$c"; done; }
pids="$Q $(desc "$Q")"
for p in $pids; do
    cmd=$(ps -o cmd= -p "$p" 2>/dev/null) || continue
    if echo "$cmd" | grep -qE "t2r_b1_prep_queue|t2r_b1_uv|l6_ao|l6_head_layout|heavyslot|heavy.sh|run_creature_blender|blender|creature_workspace|^sleep|python3"; then
        echo "stop $p: ${cmd:0:120}"
        kill "$p" 2>/dev/null
    else
        echo "left $p (not mine to stop): ${cmd:0:120}"
    fi
done
sleep 3
echo "######## swapped at $STOP $(date +%H:%M:%S); new queue: $NEW" >> "$LOG"
bash "$S/t2r_b1_prep_queue.sh" $NEW >> "$LOG" 2>&1
