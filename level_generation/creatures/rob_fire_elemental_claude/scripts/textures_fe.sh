#!/usr/bin/env bash
# Runtime maps of the three tiers from their Meshy retextures on the locked uv_v1 layout (TEXTURE_QUALITY_PASS.md §3
# steps 4-6): prepare_maps.py (colour 4K -> 2K once, normal and metal/rough 1K), maps_fe.py (tier C de-specular,
# emissive hair and cracks), gentle grade with the body AO (textures/ao_body_v1.png), nearest-texel gutter re-fill
# last on every map (work/body_v1s.glb: the split-leg body). Usage: scripts/textures_fe.sh [tiers, default "a b c"]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
shared=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$shared/gltf_venv/bin/python
for t in ${1:-a b c}; do
  p=$here/textures/rob_$t
  $G $here/scripts/prepare_maps.py $here/meshy/body_retexture_${t}_v1 $p
  $G $here/scripts/maps_fe.py $p $t $here/textures/hair_mask.png
  $G $shared/grade_basecolor.py --ao $here/textures/ao_body_v1.png --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.06 --saturation 1.15 ${p}_basecolor.png | tail -1
  mv ${p}_basecolor.png ${p}_basecolor_ungraded.png
  mv ${p}_basecolor_graded.png ${p}_basecolor.png
  $G $shared/gutter_fill.py $here/work/body_v1s.glb ${p}_basecolor.png ${p}_normal.png ${p}_metal_rough.png \
    ${p}_emissive.png --in-place 2>&1 | grep GUTTER
done
