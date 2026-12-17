#!/bin/bash
# Lane L1: print one line per finished Codex run (its codex_last_message_<label>.md appears or the log stops with an
# error), exit when all are done.
#     l1_watch_runs.sh <label> <folder> ...
set -u
LABEL=$1
shift
declare -A done_
total=$#
n=0
while true; do
    for d in "$@"; do
        [ -n "${done_[$d]:-}" ] && continue
        if [ -s "$d/codex_last_message_$LABEL.md" ]; then
            done_[$d]=1; n=$((n + 1))
            echo "finished $LABEL: $d"
        elif [ -f "$d/codex_run_$LABEL.log" ] && grep -q -E "^ERROR|stream error|Traceback" "$d/codex_run_$LABEL.log"; then
            done_[$d]=1; n=$((n + 1))
            echo "ERROR in $LABEL: $d"
        fi
    done
    [ $n -ge $total ] && exit 0
    sleep 15
done
