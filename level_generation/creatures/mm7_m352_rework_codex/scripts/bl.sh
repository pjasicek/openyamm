#!/usr/bin/env bash
set -eu
proj=$(cd -- "$(dirname -- "$0")/.." && pwd)
repo=$(cd -- "$proj/../../.." && pwd)
cd "$repo"
token=$(jq -er .token output/creature_3d_locks/mm7_m352.json)
script=$1
shift
export TMPDIR="$proj/work/tmp" BLENDER_USER_EXTENSIONS="$HOME/.config/blender/5.2/extensions"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
rc=0
out=$(output/xeen_model_remake/heavyslot.sh 16 tools/run_creature_blender.sh --token "$token" "level_generation/creatures/mm7_m352_rework_codex/scripts/$script" "$@") || rc=$?
log=${out#Blender log: }
if [[ -f "$log" ]]; then cp "$log" "$proj/work/${script%.py}.log"; tail -12 "$log"; else echo "$out"; fi
exit "$rc"
