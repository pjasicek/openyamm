#!/usr/bin/env bash
# One Blender script of this project: b.sh <cap GB> <script.py> [args]. Log in work/logs/, last lines printed.
D=$(dirname "$(realpath "$0")"); export TMPDIR="$D/../work/tmp"; export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
c=$1; s=$2; shift 2; n="${s%.py}_$*"; l="$D/../work/logs/$(echo "$n" | tr -c 'A-Za-z0-9\n' _ | cut -c1-110).log"
"$D/../../opus_wave/heavy3.sh" "$c" timeout "${LIMIT:-900}" /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$s" -- "$@" > "$l" 2>&1; r=$?
grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend|mantaflow)|Blender (quit|5)|heavy.sh: waiting' "$l" | tail -"${TAIL:-12}"; exit $r
