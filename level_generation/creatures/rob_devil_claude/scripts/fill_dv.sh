#!/usr/bin/env bash
# Nearest-texel gutter re-fill (gutter_fill.py), last step on every map before the export, on the full layout (the
# body upload lacks the whip's charts): work/layout_v1.glb = export_quick of work/uv_v1.blend; the head set on the
# head upload's HeadUV layout (the one its paint used).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
F=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gutter_fill.py
T="$here/textures"
"$G" "$F" "$here/work/layout_v1.glb" "$T/dv_basecolor.png" "$T/dv_normal_1k.png" "$T/dv_metal_rough_1k.png" \
  "$T/dv_region_mask.png" "$T/dv_emission_mask.png" --in-place 2>&1 | grep -v Unexpected | tail -2
if [[ -f "$T/dv_head_basecolor.png" ]]; then
  "$G" "$F" "$here/uploads/meshy/head_v1.glb" "$T/dv_head_basecolor.png" "$T/dv_head_normal_1k.png" \
    "$T/dv_head_metal_rough_1k.png" "$T/dv_head_region_mask.png" "$T/dv_head_emission_mask.png" --in-place 2>&1 | grep -v Unexpected | tail -2
fi
