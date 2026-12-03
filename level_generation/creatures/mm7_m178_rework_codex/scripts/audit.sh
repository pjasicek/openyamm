#!/usr/bin/env bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
shared="$project/../claude_shared"
export TMPDIR="$project/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
label=$1
model="$project/export/mm7_m178.glb"
if [[ $label == before ]]; then model="$project/work/before_rework/mm7_m178.glb"; fi
out="$project/review/$label"
python3 "$shared/motion_audit.py" "$model" --out "$out"
python3 "$shared/texture_quality.py" "$model" --json "$out/atlas.json" > "$out/atlas.txt"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$model" > "$out/winding.txt"
python3 "$shared/flat_shading_check.py" "$model" > "$out/shading.txt"

python3 "$shared/../audit_mm678_20261111/fixes/rebuild_measure.py" "$out/mm7_m178.json" biped standing=Standing walking=Walk2 run=Jog attack_melee=Attack attack_ranged=Attack hit=Hit dying=Death dead=Dead fidget=Fidget > "$out/score.json"
