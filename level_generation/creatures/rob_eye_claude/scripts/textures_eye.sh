#!/usr/bin/env bash
# Runtime maps of one Eye tier from its Meshy retexture on the uv_<rev> layout (TEXTURE_QUALITY_PASS.md section 3):
# colour 4K -> 2K once, normal and metal/rough 1K (prepare_maps.py), gentle grade with textures/ao_<rev>.png (fine
# detail kept at 65 %: the reviewers asked to soften the tentacles' scale pattern), nearest-texel gutter re-fill last.
# Usage: scripts/textures_eye.sh <rev> <tier> <meshy job dir>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude
cs=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$cs/gltf_venv/bin/python
rev=$1; tier=$2; job=$3
p="$here/textures/rob_eye_$tier"
python3 "$here/scripts/prepare_maps.py" "$job" "$p"
python3 "$cs/grade_basecolor.py" --ao "$here/textures/ao_$rev.png" --fine 0.65 --local 0.3 --ao-strength 0.5 \
  --contrast 1.06 --saturation 1.1 "${p}_basecolor.png" | tail -1
mv "${p}_basecolor.png" "${p}_basecolor_ungraded.png"
mv "${p}_basecolor_graded.png" "${p}_basecolor.png"
"$G" "$cs/gutter_fill.py" "$here/work/skinned_$rev.glb" "${p}_basecolor.png" "${p}_normal.png" "${p}_metal_rough.png" \
  --in-place 2>&1 | grep GUTTER
