#!/usr/bin/env bash
# Spot check of the cooked normal strength (sidecar normal_relief) in the review viewer: dragon, ancient vampire,
# soldier, authored scale against the cooked one, three views each, one sheet per creature.
# Usage: relief_check.sh   (after the models are cooked)
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
C=$repo/level_generation/creatures
O=$C/rise_of_baa/relief_check   # three levels under creatures/ like a project viewer: its vendor path is relative
S=$C/rise_of_baa/scripts
SHOTS=$C/mm8_m424_claude/scripts/viewer_shots.mjs
mkdir -p "$O"
check() {
  local key=$1 proj=$2 glb=$3 runtime=$4; shift 4
  python3 "$S/relief_viewer.py" "$C/$proj/review/viewer" "$glb" "$repo/assets_dev/engine/models/$runtime" "$O/$key"
  local url=http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/relief_check/$key/
  local stem=${glb%.glb}
  for tag in authored cooked; do
    node "$SHOTS" "${url}?model=${stem}_${tag}" "$O/$key/shots_$tag" "$@" | tail -1
  done
  python3 "$S/relief_sheet.py" "$O/${key}_sheet.png" "$O/$key/shots_authored" "$O/$key/shots_cooked"
}
check dragon rob_dragon_claude rob_dragon_a_installed.glb rob_dragon.glb \
  q:Standing:0:quarter:body f:Standing:0:front:body h:Standing:0:quarter:head
check vampire rob_ancient_vampire_claude rob_ancient_vampire_a_installed.glb rob_ancient_vampire.glb \
  q:Standing:0:quarter:body f:Standing:0:front:body h:Standing:0:quarter:head
check soldier rob_soldier_claude rob_soldier_a_installed.glb rob_soldier.glb \
  q:Standing:0:quarter:body f:Standing:0:front:body h:Standing:0:quarter:head
