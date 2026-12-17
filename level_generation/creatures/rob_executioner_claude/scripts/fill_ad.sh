#!/usr/bin/env bash
# Nearest-texel gutter re-fill (gutter_fill.py), last step on every map before the export: the body set on the body
# upload's UVMap layout, the head set on the head upload's HeadUV layout (the layouts their paints used).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
F=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gutter_fill.py
T="$here/textures"
"$G" "$F" "$here/uploads/meshy/body_v1.glb" "$T/ad_basecolor.png" "$T/ad_normal_1k.png" "$T/ad_metal_rough_1k.png" \
  "$T/ad_region_mask.png" "$T/ad_emission_mask.png" --in-place 2>&1 | grep -v Unexpected | tail -2
"$G" "$F" "$here/uploads/meshy/head_v1.glb" "$T/ad_head_basecolor.png" "$T/ad_head_normal_1k.png" \
  "$T/ad_head_metal_rough_1k.png" "$T/ad_head_region_mask.png" "$T/ad_head_emission_mask.png" --in-place 2>&1 | grep -v Unexpected | tail -2
