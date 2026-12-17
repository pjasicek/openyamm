#!/usr/bin/env bash
# Nearest-texel gutter re-fill (gutter_fill.py), last step on every map before the export: body set on the body
# upload's UVs, head set on the head upload's UVs (the same layouts the paint used).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
F=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gutter_fill.py
T="$here/textures"
"$G" "$F" "$here/texturing/body_upload_v1.glb" "$T/hd_basecolor.png" "$T/hd_normal_2k.png" "$T/hd_metal_rough_1k.png" \
  "$T/hd_region_mask.png" "$T/hd_emission_mask.png" --in-place 2>&1 | tail -2
"$G" "$F" "$here/texturing/head_upload_v1.glb" "$T/hd_head_basecolor.png" "$T/hd_head_normal_1k.png" \
  "$T/hd_head_metal_rough_1k.png" "$T/hd_head_region_mask.png" --in-place 2>&1 | tail -2
