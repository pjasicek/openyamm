#!/usr/bin/env bash
# Soldier emblem cameras for tiers A and B in a rob_soldier review viewer: body front and three-quarter, chest
# front and three-quarter close-ups. Usage: shots.sh <viewer dir name under rob_soldier_claude/review> <model suffix,
# e.g. installed> <out dir>
set -euo pipefail
V=$1; SUF=$2; OUT=$3
URL=http://127.0.0.1:8912/level_generation/creatures/rob_soldier_claude/review/$V/
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs
for t in a b; do
  mkdir -p "$OUT/$t"
  timeout 600 node "$S" "${URL}?model=rob_soldier_${t}_$SUF" "$OUT/$t" \
    f:Standing:0:front:body q:Standing:0:quarter:body \
    chest_f:Standing:0:front:body:0,1.3,1.05:0,1.22,0 chest_q:Standing:0:quarter:body:0.7,1.35,0.8:0,1.22,0 | tail -1
done
