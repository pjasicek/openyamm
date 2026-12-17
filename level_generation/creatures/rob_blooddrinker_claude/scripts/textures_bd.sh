#!/usr/bin/env bash
# Runtime maps of the body and the wings from their Meshy retextures (TEXTURE_QUALITY_PASS.md section 3 steps 4-6):
# colour 4K -> 2K once, normal and metal/rough 1K (prepare_maps.py), gentle grade with the part's AO bake, nearest-texel
# gutter re-fill last on every map (UVs from the part's upload GLB). Usage: scripts/textures_bd.sh <rev>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude
cs=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$cs/gltf_venv/bin/python
rev=$1
for part in body wings; do
  p="$here/textures/rob_bd_$part"
  python3 "$here/scripts/prepare_maps.py" "$here/meshy/${part}_retexture_$rev" "$p"
  python3 "$cs/grade_basecolor.py" --ao "$here/textures/ao_${part}_$rev.png" --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.06 --saturation 1.1 "${p}_basecolor.png" | tail -1
  mv "${p}_basecolor.png" "${p}_basecolor_ungraded.png"
  mv "${p}_basecolor_graded.png" "${p}_basecolor.png"
  "$G" "$cs/gutter_fill.py" "$here/texturing/${part}_upload_$rev.glb" "${p}_basecolor.png" "${p}_normal.png" \
    "${p}_metal_rough.png" --in-place 2>&1 | grep GUTTER | sed 's/.*: islands/islands/'
done
