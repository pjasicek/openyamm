#!/usr/bin/env bash
# One Blender script on the second machine if a slot is free (straight on this repository), else here. r.sh <cap GB> <script.py> [args]
D=$(dirname "$(realpath "$0")"); c=$1; s=$2; shift 2; l="$D/../work/logs/r_${s%.py}_$$.log"
CAP=$c "$D/../../opus_wave/on_server.sh" /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$s" -- "$@" > "$l" 2>&1; r=$?
if [ $r = 75 ]; then exec "$D/b.sh" "$c" "$s" "$@"; fi
grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend|mantaflow)|Blender (quit|5)' "$l" | tail -"${TAIL:-12}"; exit $r
