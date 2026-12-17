#!/usr/bin/env bash
# Candidate v5 of rob_manticore from the v4 export (0 credits, no rebuild):
# 0. the two quad holes in the wing membrane closed (fill_holes.py; the "dark square" of the sheets was the right
#    wing's hole showing the background), their UV quads painted with membrane;
#    and the dark rims round them painted over (hole_rims.py);
# 1. the dark squares on the right wing painted out by hand (wing_square_paint.py) in the wing maps embedded in the GLB
#    (the normal map is the prepared one, so the paint runs on the embedded images) and in textures/ for the record;
# 2. wings grown 1.7x about their roots, V spread wider (BASE_RAISE 20), Dead and Death poses for the longer wings
#    (wing_scale.py with work/wscale/g4.json);
# 3. winding.
set -euo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
repo=/home/pjasicek/github/OpenYAMM
w=$M/work/sqp
mkdir -p "$w"
[[ -f "$M/export/rob_manticore_v4.glb" ]] || cp "$M/export/rob_manticore.glb" "$M/export/rob_manticore_v4.glb"
v4=$M/export/rob_manticore_v4.glb
"$P" "$M/scripts/extract_image.py" "$v4" 9 "$w/emb_basecolor.png"
"$P" "$M/scripts/extract_image.py" "$v4" 10 "$w/emb_metal_rough.png"
"$P" "$M/scripts/extract_image.py" "$v4" 11 "$w/emb_normal.png"
python3 "$M/scripts/wing_square_paint.py" "$w/emb" "$w/emb_painted" "$M/review/wing_squares_masks.png"
"$P" "$M/scripts/fill_holes.py" "$v4" "$w/v4_filled.glb" "$w/hole_quads.json" | grep -E "HOLES|FILLED"
"$P" "$M/scripts/hole_rims.py" "$v4" "$w/emb_painted" "$w/emb_final" | grep -E "RIM"
"$P" "$M/scripts/swap_wing_maps.py" "$w/v4_filled.glb" "$w/v5_tex.glb" "$w/emb_final" | grep SWAPPED
# textures/ for the record (the unpainted maps stay in work/)
for k in basecolor normal metal_rough; do
  [[ -f "$M/work/rob_ma_wings_${k}_before_squares.png" ]] || cp "$M/textures/rob_ma_wings_${k}.png" "$M/work/rob_ma_wings_${k}_before_squares.png"
  cp "$M/work/rob_ma_wings_${k}_before_squares.png" "$w/orig_$k.png"
done
python3 "$M/scripts/wing_square_paint.py" "$w/orig" "$w/tex_painted" "$w/tex_masks.png"
"$P" "$M/scripts/hole_rims.py" "$v4" "$w/tex_painted" "$w/tex_final" | grep -E "RIM"
for k in basecolor normal metal_rough; do
  cp "$w/tex_final_$k.png" "$M/textures/rob_ma_wings_$k.png"
done
"$P" "$M/scripts/wing_scale.py" "$w/v5_tex.glb" "$M/export/rob_manticore.glb" 1.7 "$M/work/wscale/g4.json" | grep -E "WING SCALE|WING ROOTS" | cut -c1-200
"$P" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$M/export/rob_manticore.glb" 2>&1 | grep WINDING
ls -la "$M/export/rob_manticore.glb"
