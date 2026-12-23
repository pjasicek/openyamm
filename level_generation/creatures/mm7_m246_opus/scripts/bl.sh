#!/usr/bin/env bash
# bl.sh <cap GB> <script.py> [args]: one Blender step of this project in a wave slot. Log: work/logs/<script args>.log
D=$(dirname "$(realpath "$0")"); export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
cap=$1; s=$2; shift 2; n="${s%.py} $*"; n=${n//$(realpath "$D\/..")/}; n=${n//[^A-Za-z0-9]/_}; l="$D/../work/logs/${n:0:90}.log"
"$D/../../opus_wave/heavy3.sh" "$cap" timeout ${LIMIT:-900} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$s" -- "$@" > "$l" 2>&1; c=$?
grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy.sh: waiting' "$l" | tail -${TAIL:-25}; exit $c
