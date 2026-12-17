#!/usr/bin/env bash
# Viewer shots of rob_imp (Standing and Walk are the base's Flight loop; Attack at the claw contact 0.774 s; Hit;
# Death's end), then a contact sheet. CREATURE_3D_TOKEN = the rob_imp lease token.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_imp_claude
token=${CREATURE_3D_TOKEN:?set CREATURE_3D_TOKEN to the rob_imp lease token}
python3 "$repo/tools/run_creature_review.py" --project "$p" --token "$token" --tier rob_imp_a_candidate shots \
  imp_a_standing_front:Flight:0:front:body imp_a_standing_quarter:Flight:0:quarter:body \
  imp_a_standing_left:Flight:0:left:body imp_a_standing_right:Flight:0:right:body \
  imp_a_walk_quarter:Flight:1.0:quarter:body \
  imp_a_attack_quarter:Attack:0.774:quarter:body imp_a_hit_quarter:Hit:0.3:quarter:body \
  imp_a_die_quarter:Death:1.25:quarter:body imp_a_head_front:Flight:0:front:head \
  imp_a_head_quarter:Flight:0:quarter:head
s=$p/review/shots
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py" "$p/review/shots_sheet_a.png" 3 520 \
  $s/imp_a_standing_front.png $s/imp_a_standing_quarter.png $s/imp_a_standing_left.png $s/imp_a_walk_quarter.png \
  $s/imp_a_attack_quarter.png $s/imp_a_hit_quarter.png $s/imp_a_die_quarter.png $s/imp_a_head_front.png \
  $s/imp_a_head_quarter.png
