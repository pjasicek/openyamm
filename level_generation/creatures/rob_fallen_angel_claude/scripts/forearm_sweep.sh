#!/usr/bin/env bash
# Forearm sweep (rob_fix_fa, 2026-12-12): rest-pose forearm shots (front, outside, back; textured, plus clay outside)
# of installed rob_* models built on MM6-MM8 bases with the numpy renderer (soft_shots.py), one sheet per model in
# review/forearm_fix/sweep/<stem>_sheet.png. Usage: forearm_sweep.sh <model stem> [...]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
src=/home/pjasicek/github/OpenYAMM/assets_source/engine/models
o=$here/review/forearm_fix/sweep
mkdir -p "$o"
for m in "$@"; do
  FA_VIEWS=front,side,back FA_SCALE=${FA_SCALE:-0.5} timeout 900 "$G" "$here/scripts/soft_shots.py" "$src/$m.glb" \
    "$o/$m/s" rest 2>&1 | grep -E "SOFT|Error|Trace" | cut -c1-200
  python3 "$here/scripts/forearm_sheet.py" "$o/${m}_sheet.png" 4 450 "$m rest pose: R arm (top), L arm (bottom)" \
    "$o/$m/s_rest_R_front_tex.png" "$o/$m/s_rest_R_side_tex.png" "$o/$m/s_rest_R_back_tex.png" \
    "$o/$m/s_rest_R_side_clay.png" \
    "$o/$m/s_rest_L_front_tex.png" "$o/$m/s_rest_L_side_tex.png" "$o/$m/s_rest_L_back_tex.png" \
    "$o/$m/s_rest_L_side_clay.png"
done
