#!/usr/bin/env bash
# Viewer shots (run_creature_review.py shots) of one viewer model and a sheet review/sheet_<id>_<rev>.png, 4 per row.
# Usage: scripts/shots.sh <project dir> <token> <viewer model id> <rev> <name:Clip:time:view:focus> ...
set -euo pipefail
here=$1; token=$2; id=$3; rev=$4; shift 4
repo=/home/pjasicek/github/OpenYAMM
specs=(); files=()
for s in "$@"; do
  specs+=("${id}_${rev}_$s"); files+=("${id}_${rev}_${s%%:*}.png")
done
mkdir -p "$here/review/shots"
python3 "$repo/tools/run_creature_review.py" --project "$here" --token "$token" --tier "$id" shots "${specs[@]}" | tail -1
python3 "$repo/level_generation/creatures/rob_winged_priest_claude/scripts/sheet.py" "$here/review/sheet_${id}_${rev}.png" \
  4 420 "${files[@]/#/$here/review/shots/}"
ls -la "$here/review/sheet_${id}_${rev}.png"
