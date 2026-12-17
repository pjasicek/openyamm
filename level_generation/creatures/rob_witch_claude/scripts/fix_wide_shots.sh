#!/usr/bin/env bash
# fix_wide_shots.sh <project dir> <grip viewer model id> <out dir> <title>: wider shots (0.9 m) round the prop hand at
# run_gates' worst prop-into-body frames (Standing 2.0 s, Fidget 1.44 s, AttackMelee 0.10 s), front, side and below
# (fix lane, 2026-12-12).
set -uo pipefail
P=$1; id=$2; out=$3; title=$4
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts
timeout 1200 "$G" "$S/hand_shots.py" "$P/review/viewer_grip" "$id" "$out" "$title" \
  stand2:Standing:2.0 fidget144:Fidget:1.44 melee010:AttackMelee:0.10 --views front,side,below --dist 0.9 2>&1 | tail -2
