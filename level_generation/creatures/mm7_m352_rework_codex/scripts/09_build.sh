#!/usr/bin/env bash
# Called inside a 16 GB slot. Blender is a single four-thread lease-guarded invocation.
set -eu
proj=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$proj/../../.." && pwd)
cd "$repo"
token=$(jq -er .token output/creature_3d_locks/mm7_m352.json)
export TMPDIR="$proj/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1 BLENDER_USER_EXTENSIONS="$HOME/.config/blender/5.2/extensions"
rc=0
out=$(tools/run_creature_blender.sh --token "$token" "level_generation/creatures/mm7_m352_rework_codex/scripts/09_lods.py") || rc=$?
log=${out#Blender log: }
cp "$log" "$proj/work/09_lods.log"
tail -14 "$log"
if [[ $rc != 0 ]] || [[ ! -s "$proj/work/09_lods.glb" ]]; then exit 1; fi
cd "$proj"
scripts/09_far.sh
