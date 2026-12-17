#!/usr/bin/env bash
# Viewer shots of every rob_rat tier (Standing, Walk, Attack, Hit, Die, head), then a contact sheet per tier.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_rat_claude
token=${CREATURE_3D_TOKEN:?set CREATURE_3D_TOKEN to the rob_rat lease token}
for t in a b c; do
  python3 "$repo/tools/run_creature_review.py" --project "$p" --token "$token" --tier "rob_rat_${t}_candidate" shots \
    "rat_${t}_standing_front:Standing:0:front:body" "rat_${t}_standing_quarter:Standing:0:quarter:body" \
    "rat_${t}_standing_right:Standing:0:right:body" "rat_${t}_walk_quarter:Walk2:0.15:quarter:body" \
    "rat_${t}_attack_quarter:Attack:0.451:quarter:body" "rat_${t}_hit_quarter:Hit:0.3:quarter:body" \
    "rat_${t}_die_quarter:Death:1.0:quarter:body" "rat_${t}_head_quarter:Standing:0:quarter:head" \
    "rat_${t}_head_front:Standing:0:front:head"
  s=$p/review/shots
  python3 "$repo/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py" "$p/review/shots_sheet_${t}.png" 3 520 \
    $s/rat_${t}_standing_front.png $s/rat_${t}_standing_quarter.png $s/rat_${t}_standing_right.png \
    $s/rat_${t}_walk_quarter.png $s/rat_${t}_attack_quarter.png $s/rat_${t}_hit_quarter.png \
    $s/rat_${t}_die_quarter.png $s/rat_${t}_head_quarter.png $s/rat_${t}_head_front.png
done
