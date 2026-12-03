#!/usr/bin/env bash
# Build the private lower-polygon alternative with the project's UV-correspondence baker.
set -eu
project="$(cd "$(dirname "$0")/.." && pwd)"
kit="$project/../lod_repair_claude"
py="$kit/venv/bin/python"
d="$project/work/far"
mkdir -p "$d"
export TMPDIR="$project/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$project/scripts/protect.py"
if [[ -f "$d/built.glb" && -f "$d/maps/lod1_p0_normal.png" ]]; then cp "$d/built.glb" "$d/previous-built.glb"; fi
"$py" "$project/scripts/far_mesh.py" "$project/export/mm8_m440.glb" M440 "$d/built.glb" '1:.50,2:.25,3:.157'
levels=1,2,3
plan=1:1024,2:512,3:256
if [[ -f "$d/previous-built.glb" ]] && python3 "$project/scripts/identical_lod1.py" "$d/previous-built.glb" "$d/built.glb"; then
    levels=2,3
    plan=2:512,3:256
fi
"$py" "$kit/scripts/unwrap_lods.py" "$d/built.glb" M440 "$d/maps" "$plan"
"$py" "$kit/scripts/transfer_textures.py" "$d/built.glb" M440 "$d/maps" "$levels"
"$py" "$kit/scripts/apply_bake.py" "$d/built.glb" M440 "$d/maps" "$d/ogre.glb" 1,2,3
