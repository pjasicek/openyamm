#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
mod=../lod_repair_claude/scripts
py=$(realpath ../lod_repair_claude/venv/bin)/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
python3 scripts/09_variants.py
# Both raw 4K paints measure below -0.91. Padding and neutral skin reduce the body’s measured slope to -0.40.
python3 ../../../tools/normal_map_convention.py --threshold .30 work/09_variants.glb >review/gates/09_normal_inputs.log
"$py" "$mod/unwrap_lods.py" work/09_variants.glb M352 work/09_bake '2:512,3:256'
"$py" "$mod/transfer_textures.py" work/09_variants.glb M352 work/09_bake
"$py" "$mod/apply_bake.py" work/09_variants.glb M352 work/09_bake work/09_preclearance.glb '2,3'
