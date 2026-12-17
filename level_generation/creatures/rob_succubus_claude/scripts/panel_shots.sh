#!/usr/bin/env bash
# panel_shots.sh <project dir> <viewer model id> <out dir>: the gown panels in the viewer at the moments panel_eval.py
# found worst before panel_thigh.py (attacks, Running, Hit, Death) and in Dead; contact sheet <out dir>/panels_sheet.png.
set -uo pipefail
P=$1; MID=$2; OUT=$3
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
rel=${P#/home/pjasicek/github/OpenYAMM/}
mkdir -p "$OUT"
timeout 600 node "$R/mm8_m424_claude/scripts/viewer_shots.mjs" \
  "http://127.0.0.1:8912/$rel/review/viewer/index.html?model=$MID" "$OUT" \
  melee:AttackMelee:0.53:quarter:skirt ranged:AttackRanged:0.63:front:skirt ranged_side:AttackRanged:0.63:right:skirt \
  run:Running:0.6:quarter:skirt hit:Hit:0.27:quarter:skirt death:Death:0.63:right:skirt \
  dead:Dead:0:quarter:body dead_side:Dead:0:right:body 2>&1 | tail -2
"$R/claude_shared/gltf_venv/bin/python" "$R/rob_witch_claude/scripts/shot_sheet.py" "$OUT/panels_sheet.png" 4 420 \
  "$OUT"/melee.png "$OUT"/ranged.png "$OUT"/ranged_side.png "$OUT"/run.png "$OUT"/hit.png "$OUT"/death.png \
  "$OUT"/dead.png "$OUT"/dead_side.png
