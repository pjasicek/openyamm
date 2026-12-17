#!/usr/bin/env bash
# Runtime maps of one Manticore paint (a body tier or the wings) from its Meshy retexture (TEXTURE_QUALITY_PASS.md §3):
# colour 4K -> 2K once, normal and metal/rough 1K (prepare_maps.py), gentle grade with the part's AO, nearest-texel
# gutter re-fill last on every map (UVs from work/skinned_v2.glb: body v1 layout, wings v2 layout).
# Usage: scripts/textures_ma.sh <ao png> <meshy job dir> <out prefix> <uv npz>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
cs=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$cs/gltf_venv/bin/python
ao=$1; job=$2; p=$3; uvsrc=$4
python3 "$here/scripts/prepare_maps.py" "$job" "$p"
python3 "$cs/grade_basecolor.py" --ao "$ao" --fine 1.0 --local 0.3 --ao-strength 0.5 \
  --contrast 1.06 --saturation 1.1 "${p}_basecolor.png" | tail -1
mv "${p}_basecolor.png" "${p}_basecolor_ungraded.png"
mv "${p}_basecolor_graded.png" "${p}_basecolor.png"
"$G" "$cs/gutter_fill.py" "$uvsrc" "${p}_basecolor.png" "${p}_normal.png" "${p}_metal_rough.png" \
  --in-place 2>&1 | grep GUTTER | sed 's/.*: islands/islands/'
