#!/usr/bin/env bash
# Runtime maps of one tier from its Meshy retexture on the locked uv_<rev>_<tier> layout (TEXTURE_QUALITY_PASS.md
# section 3 steps 4-6): colour 4K -> 2K once, normal and metal/rough 1K (prepare_maps.py), gentle grade with
# textures/ao_<rev>_<tier>.png, nearest-texel gutter re-fill last on every map.
# Usage: scripts/textures_ws.sh <rev> <tier>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
cs=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$cs/gltf_venv/bin/python
rev=$1; t=$2
p="$here/textures/rob_ws_$t"
python3 "$here/scripts/prepare_maps.py" "$here/meshy/body_${t}_$rev" "$p"
python3 "$cs/grade_basecolor.py" --ao "$here/textures/ao_${rev}_$t.png" --fine 1.0 --local 0.3 --ao-strength 0.5 \
  --contrast 1.06 --saturation 1.1 "${p}_basecolor.png" | tail -1
mv "${p}_basecolor.png" "${p}_basecolor_ungraded.png"
mv "${p}_basecolor_graded.png" "${p}_basecolor.png"
"$G" "$cs/gutter_fill.py" "$here/work/skinned_${rev}_$t.glb" "${p}_basecolor.png" "${p}_normal.png" \
  "${p}_metal_rough.png" --in-place 2>&1 | grep GUTTER | sed 's/.*: islands/islands/'
