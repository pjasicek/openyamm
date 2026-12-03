#!/usr/bin/env bash
set -eu
project=level_generation/creatures/mm7_m406_rework_codex
work=$project/work/lods
mkdir -p "$work"
source=level_generation/creatures/lod_repair_claude
py=$source/venv/bin/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cp --reflink=auto "$project/export/mm7_m406.glb" "$work/near.glb"
"$py" "$source/scripts/build_lods.py" "$work/near.glb" M406 "$work/build.glb" '1:.5,2:.25,3:.125'
"$py" "$source/scripts/unwrap_lods.py" "$work/build.glb" M406 "$work/bake" '2:512,3:256'
"$py" "$source/scripts/transfer_textures.py" "$work/build.glb" M406 "$work/bake"
"$py" "$source/scripts/apply_bake.py" "$work/build.glb" M406 "$work/bake" "$work/final.glb" 2,3
python3 "$project/scripts/head_bob_fix.py" "$work/final.glb" "$project/export/mm7_m406.glb"
