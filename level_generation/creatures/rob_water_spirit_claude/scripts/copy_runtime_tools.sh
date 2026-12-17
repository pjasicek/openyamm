#!/usr/bin/env bash
# Copies the runtime build tools from the Fallen Angel project (one-paint V splice without new joints, LOD1 seam
# loop, shadow LODs, ladder step, shadow feet) and points them at the gorgon (M282, its elbows ForeArm_L/R).
set -euo pipefail
src=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/scripts
dst=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/scripts
for f in glb.py glb_summary.py prepare_maps.py build_lods_seam.py lod1_escape_points.py shrink_shadow_lods.py \
         shadow_feet.py ladder_step.py lod1_seam_loop.sh base_lows.py gates_diff.py motion_compare.py; do
  cp "$src/$f" "$dst/$f"
done
cp "$src/splice_fa.py" "$dst/splice_ws.py"
sed -i "s/ELBOW_JOINTS = ('B_L_Forearm', 'B_R_Forearm')   # Fallen Angel (mm7_m150) rig/ELBOW_JOINTS = ('ForeArm_L', 'ForeArm_R')   # gorgon (mm7_m282) rig/" "$dst/build_lods_seam.py"
sed -i "s/'M150'/'M282'/" "$dst/shrink_shadow_lods.py" "$dst/shadow_feet.py"
sed -i "s/2b4897b03dec49d4a1909dbc519ef79a/99637be3a5b7436b91728608806479cf/; s/rob_fallen_angel_claude/rob_water_spirit_claude/g; s/ M150 / M282 /" "$dst/lod1_seam_loop.sh"
sed -i '1s/^"""Fallen Angel (from the winged priest splice_body.py, no new joints)/"""Water spirit (copied from the Fallen Angel splice_fa.py, no new joints)/' "$dst/splice_ws.py"
grep -n "M150\|fallen\|B_L_Forearm\|2b4897b0" "$dst"/lod1_seam_loop.sh "$dst"/build_lods_seam.py "$dst"/shrink_shadow_lods.py "$dst"/shadow_feet.py "$dst"/splice_ws.py || echo "no Fallen Angel names left"
