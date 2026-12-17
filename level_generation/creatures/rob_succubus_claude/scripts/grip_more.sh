#!/usr/bin/env bash
# grip_more.sh: textured grip close-ups at the idle and attack moments grip_review.sh leaves out (Fidget across its
# length, the attacks' wind-ups and follow-throughs, Running, Hit), from the grip viewers of the last grip_review run
# (Witch v8, Succubus v6). Sheets in review/grip_eye/<tag>_more/.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts
M="fidget1:Fidget:1.1 fidget2:Fidget:2.25 fidget3:Fidget:3.4 meleewind:AttackMelee:0.35 meleefollow:AttackMelee:1.1
   castwind:AttackRanged:0.45 castfollow:AttackRanged:1.3 run:Running:0.35 hit:Hit:0.4"
timeout 1500 "$G" "$S/hand_shots.py" "$R/rob_witch_claude/review/viewer_grip" wi_a_v8g \
  "$R/rob_witch_claude/review/grip_eye/v8_more" "Witch v8 wand hand (free arm hidden)" $M \
  --views palm,back,radial,below --dist 0.30 2>&1 | tail -2
timeout 1500 "$G" "$S/hand_shots.py" "$R/rob_succubus_claude/review/viewer_grip" su_a_v6g \
  "$R/rob_succubus_claude/review/grip_eye/v6_more" "Succubus v6 staff hand (free arm hidden)" $M \
  --views palm,back,radial,below --dist 0.30 2>&1 | tail -2
