#!/usr/bin/env bash
# Crossbowman (lane L6b): the both-hand grip close-up sheets and head close-ups from the final export's review GLBs
# (work/l6b/view3, xb_viewer.py): per hand 4 moments x 4 views in the hand's own frame (xb_pose_render.py), one sheet
# per hand (review/grip_xb/grip_R.png and grip_L_hand.png, 16 panels); the left support hand's sheet grip_L.png in the
# crossbow's frame (xb_grip_l_sheet.sh: from the prod end, below, far side, near side, clipped to a slab round the
# hand, so neither the body nor the prod hides it); heads per tier at Standing 0 (review/grip_xb/head_<t>.png).
# Usage: xb_grip_sheets.sh <lease token>
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
OUT=$P/review/grip_xb
mkdir -p "$OUT/raw"
MOM_R="Standing:1.233 Walking:0.6 Attack:0.567 Death:0.5"
MOM_L="Standing:1.233 Walking:0.6 Attack:0.567 Hit:0.333"
specs=()
for m in $MOM_R; do for v in R_front R_palm R_distal R_radial; do specs+=("$m:$v"); done; done   # R_back: the quiver
for m in $MOM_L; do for v in L_back L_palm L_distal L_radial; do specs+=("$m:$v"); done; done
H=$R/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh
"$H" 16 "$R/tools/run_creature_blender.sh" --token "$1" \
  level_generation/creatures/rob_crossbowman_claude/scripts/xb_pose_render.py \
  "$P/work/l6b/view3/rob_crossbowman_a.glb" "$OUT/raw/a" 512 "${specs[@]}" | grep -E "Traceback|Error" || true
for t in a b c; do
  "$H" 16 "$R/tools/run_creature_blender.sh" --token "$1" \
    level_generation/creatures/rob_crossbowman_claude/scripts/xb_pose_render.py \
    "$P/work/l6b/view3/rob_crossbowman_$t.glb" "$OUT/raw/head_$t" 768 Standing:0:head Standing:0:quarter Standing:0:back \
    | grep -E "Traceback|Error" || true
done
for side in R L; do
  [ $side = R ] && moms=$MOM_R || moms=$MOM_L
  cells=()
  for m in $moms; do
    c=${m%%:*}; t=$(printf '%.3f' "${m#*:}")
    [ $side = R ] && views="front palm distal radial" || views="back palm distal radial"
    for v in $views; do cells+=("$c $t ${side}_$v=$OUT/raw/a_${c}_${t}_${side}_$v.png"); done
  done
  [ $side = R ] && name=grip_R || name=grip_L_hand
  python3 "$P/scripts/xb_sheet.py" "$OUT/$name.png" 400 4 "${cells[@]}"
done
bash "$P/scripts/xb_grip_l_sheet.sh" "$P/work/l6b/view3/rob_crossbowman_a.glb" "$OUT/grip_L.png" "$1"
for t in a b c; do
  python3 "$P/scripts/xb_sheet.py" "$OUT/head_$t.png" 768 3 "$OUT/raw/head_${t}_Standing_0.000_head.png" \
    "$OUT/raw/head_${t}_Standing_0.000_quarter.png" "$OUT/raw/head_${t}_Standing_0.000_back.png"
done
