#!/usr/bin/env bash
# Forearm sweep: one compact sheet of several models (per row: R front, R outside, L front textured, R outside clay).
# Usage: sweep_compact.sh <out png> <stem>...
set -uo pipefail
o=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/review/forearm_fix/sweep
out=$1; shift
files=()
for m in "$@"; do
  files+=("$o/$m/s_rest_R_front_tex.png" "$o/$m/s_rest_R_side_tex.png" "$o/$m/s_rest_L_front_tex.png"
          "$o/$m/s_rest_R_side_clay.png")
done
python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/scripts/forearm_sheet.py \
  "$out" 4 340 "rows: $*" "${files[@]}"
