#!/usr/bin/env bash
set -eu
tp=../mm7_m362_texpass_claude
python3 "$tp/scripts/face_seam.py" export/mm7_m362.glb "$tp/textures/m362_tp_basecolor.png" "$tp/textures/m362_tp_region_mask.png" review/gates/face.json >review/gates/face.log
python3 ../claude_shared/flat_shading_check.py export/mm7_m362.glb >review/gates/shading.log
