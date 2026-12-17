#!/usr/bin/env bash
# fix_grip_more.sh <project dir> <grip viewer model id> <out dir> <title> [dist]: grip_more.sh's moments (Fidget across
# its length, the attacks' wind-ups and follow-throughs, Running, Hit) plus Fidget 1.44 s (run_gates' worst wand-into-
# body frame) for any tag (fix lane, 2026-12-12).
set -uo pipefail
P=$1; id=$2; out=$3; title=$4; dist=${5:-0.30}
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts
M="fidget1:Fidget:1.1 fidget144:Fidget:1.44 fidget2:Fidget:2.25 fidget3:Fidget:3.4 meleewind:AttackMelee:0.35
   meleefollow:AttackMelee:1.1 castwind:AttackRanged:0.45 castfollow:AttackRanged:1.3 run:Running:0.35 hit:Hit:0.4"
timeout 1500 "$G" "$S/hand_shots.py" "$P/review/viewer_grip" "$id" "$out" "$title" $M \
  --views palm,back,radial,below --dist "$dist" 2>&1 | tail -2
