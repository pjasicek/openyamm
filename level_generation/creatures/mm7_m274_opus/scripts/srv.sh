#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus/work/tmp
# A render or bake on the second machine, or here when its one slot is busy: srv.sh <script.py> [args]. Log: work/logs/srv_<script>.log
D=$(dirname "$(realpath "$0")"); W=$D/../../opus_wave; l="$D/../work/logs/srv_$(basename "$1" .py).log"
"$W/server_blender.sh" mm7_m274_opus -- --python "$D/$1" -- "${@:2}" > "$l" 2>&1; c=$?
if [[ $c == 75 ]]; then "$W/heavy3.sh" "${GB:-6}" /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$1" -- "${@:2}" > "$l" 2>&1; c=$?; fi
echo "== $1 -> $c"; tail -${TAIL:-4} "$l"; exit $c
