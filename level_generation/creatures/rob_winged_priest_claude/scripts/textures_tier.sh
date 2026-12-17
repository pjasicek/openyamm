#!/usr/bin/env bash
# One tier's runtime maps from its Meshy retexture on the locked layout (TEXTURE_QUALITY_PASS.md §3 steps 4-6):
# colour 4K -> 2K once, normal and metal/rough 1K (prepare_maps.py), gentle grade with the AO of the body without the
# hair shell (textures/ao_body_v4.png), scalp clean-up (scalp_clean.py, bald tiers only), nearest-texel gutter re-fill
# last on every map. Usage: scripts/textures_tier.sh <tier> <meshy job dir> [bald]
# Env: AO (default textures/ao_body_v4.png), BODY (default work/body_bald_v4.glb; tiers B and C: work/body_bc_v2.glb).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
tier=$1; job=$2; bald=${3:-}
cd "$here"
p="textures/rob_$tier"
python3 scripts/prepare_maps.py "$job" "$p"
python3 ../claude_shared/grade_basecolor.py --ao "${AO:-textures/ao_body_v4.png}" --fine 1.0 --local 0.3 --ao-strength 0.5 \
  --contrast 1.06 --saturation 1.15 "${p}_basecolor.png" | tail -1
mv "${p}_basecolor.png" "${p}_basecolor_ungraded.png"
mv "${p}_basecolor_graded.png" "${p}_basecolor.png"
if [[ "$bald" == "bald" ]]; then
  "$G" scripts/scalp_clean.py work/body_bald_v4.glb "${p}_basecolor.png" 2>&1 | grep SCALP
fi
"$G" ../claude_shared/gutter_fill.py "${BODY:-work/body_bald_v4.glb}" "${p}_basecolor.png" "${p}_normal.png" \
  "${p}_metal_rough.png" --in-place 2>&1 | grep GUTTER
