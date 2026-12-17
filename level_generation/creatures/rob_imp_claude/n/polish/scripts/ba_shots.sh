#!/usr/bin/env bash
# The before/after cameras for the texture polish: three-quarter and front (body), chest + arm close-up, wing
# close-ups (front and back of the membrane), head. Usage: ba_shots.sh <viewer dir name: viewer|viewer_stage> <out dir>
set -euo pipefail
V=$1; OUT=$2
URL=http://127.0.0.1:8912/level_generation/creatures/rob_imp_claude/n/review/$V/
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs
mkdir -p "$OUT"
timeout 600 node "$S" "$URL" "$OUT" \
  q:Standing:0:quarter:body \
  f:Standing:0:front:body \
  chest:Standing:0:quarter:arms:-0.55,1.25,1.25:0.05,1.05,0.1 \
  arm:Standing:0:front:arms:0.95,1.05,1.05:0.55,0.85,0.1 \
  wing:Standing:0:front:body:0.75,1.85,1.7:0.75,1.75,0 \
  wingb:Standing:0:back:body:-0.8,1.85,-1.7:-0.75,1.75,0 \
  head:Standing:0:quarter:head | tail -1
