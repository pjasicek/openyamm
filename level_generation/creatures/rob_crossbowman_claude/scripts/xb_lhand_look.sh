#!/usr/bin/env bash
# Crossbowman (lane L6b): quick look at the left support hand of a review GLB: Standing 1.233 and Attack 0.567, five
# hand-frame views and the lhand close-up each, one sheet. Usage: xb_lhand_look.sh <review glb> <out dir> <token>
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
GLB=$1; OUT=$2; TOK=$3
mkdir -p "$OUT"
specs=()
for m in Standing:1.233 Attack:0.567; do
  for v in L_front L_back L_palm L_distal L_radial lhand; do specs+=("$m:$v"); done
done
"$R/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$TOK" \
  level_generation/creatures/rob_crossbowman_claude/scripts/xb_pose_render.py "$GLB" "$OUT/l" 400 "${specs[@]}" \
  | grep -E "Traceback|Error" || true
cells=()
for m in Standing:1.233 Attack:0.567; do
  c=${m%%:*}; t=$(printf '%.3f' "${m#*:}")
  for v in L_front L_back L_palm L_distal L_radial lhand; do cells+=("$c $t $v=$OUT/l_${c}_${t}_$v.png"); done
done
python3 "$P/scripts/xb_sheet.py" "$OUT/sheet.png" 360 6 "${cells[@]}"
