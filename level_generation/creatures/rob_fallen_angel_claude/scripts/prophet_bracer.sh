#!/usr/bin/env bash
# Forearm sweep, rob_prophet (rob_fix_fa, 2026-12-12): the wrist cuff (mm7_m174's bracer geometry, painted as skin)
# painted as a gold bracer: bracer_paint.py on the installed LOD0 base colour and metal/rough, the region mask set to
# the capelet's gold region (G channel, so every tier gives it the capelet's ramp), a preview GLB, soft renders and a
# before/after sheet. Usage: prophet_bracer.sh <version> <t0> <t1> [extra bracer_paint args]
set -uo pipefail
s=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/scripts
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_prophet_claude
w=$p/work/forearm_fix
o=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/review/forearm_fix/prophet
v=$1; t0=$2; t1=$3; shift 3
m=$w/installed_maps
"$G" "$s/bracer_paint.py" "$p/export/rob_prophet.glb" "$m/0_m174_basecolor_1k_head_atlas.png" "$w/bc_bracer_$v.png" \
  "$w/bracer_${v}_overlay.png" --side R,L --t0 "$t0" --t1 "$t1" --colour 205,150,40 --trim 0.4 \
  --trim-colour 140,92,22 --mr-in "$m/1_m174_metal_rough_1k_head_atlas.png" --mr-out "$w/mr_bracer_$v.png" \
  --metal 0.85 --rough 0.4 "$@" 2>&1 | grep -E "REGION|BRACER|Error|Trace"
python3 "$s/region_mask_set.py" "$m/0_m174_basecolor_1k_head_atlas.png" "$w/bc_bracer_$v.png" \
  "$m/3_m174_region_mask_head_atlas.png" "$w/mask_bracer_$v.png" 0,255,0,0
"$G" "$s/glb_set_images.py" "$p/export/rob_prophet.glb" "$w/preview_bracer_$v.glb" 0="$w/bc_bracer_$v.png" \
  1="$w/mr_bracer_$v.png" 3="$w/mask_bracer_$v.png" 2>&1 | grep WROTE
FA_VIEWS=front,side,back FA_MODES=tex,clay FA_SCALE=0.3 "$G" "$s/soft_shots.py" "$w/preview_bracer_$v.glb" \
  "$o/$v" rest 2>&1 | grep -E "Error|Trace"
[ -f "$o/before2_rest_R_front_tex.png" ] || FA_VIEWS=front,side,back FA_MODES=tex FA_SCALE=0.3 "$G" "$s/soft_shots.py" \
  "$p/export/rob_prophet.glb" "$o/before2" rest 2>&1 | grep -E "Error|Trace"
f=()
for arm in R L; do
  for view in front side back; do
    f+=("$o/before2_rest_${arm}_${view}_tex.png" "$o/${v}_rest_${arm}_${view}_tex.png")
  done
done
python3 "$s/forearm_sheet.py" "$o/${v}_sheet.png" 6 450 \
  "rob_prophet wrist cuff $v: before | after (gold bracer t $t0..$t1, capelet's gold ramp); R front, side, back / L" \
  "${f[@]}"
