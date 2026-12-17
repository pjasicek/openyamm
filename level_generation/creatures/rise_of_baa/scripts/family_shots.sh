#!/usr/bin/env bash
# Lane L8: viewer shots of every tier of a rob_* family (run_creature_review.py shots), then one contact sheet per tier
# (review/shots_sheet_<letter>.png). Shot names are <family>_<letter>_<suffix>, as tiers_vs_maestro.py expects.
# usage: CREATURE_3D_TOKEN=<lease> family_shots.sh <family> <tier letters, e.g. abc> <suffix:Clip:seconds:view:focus> ...
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
fam=$1; letters=$2; shift 2
p=$repo/level_generation/creatures/rob_${fam}_claude
token=${CREATURE_3D_TOKEN:?set CREATURE_3D_TOKEN to the family lease token}
for (( i=0; i<${#letters}; i++ )); do
  t=${letters:$i:1}
  specs=()
  files=()
  for s in "$@"; do
    specs+=("${fam}_${t}_${s}")
    files+=("$p/review/shots/${fam}_${t}_${s%%:*}.png")
  done
  python3 "$repo/tools/run_creature_review.py" --project "$p" --token "$token" --tier "rob_${fam}_${t}_candidate" shots \
    "${specs[@]}"
  python3 "$repo/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py" "$p/review/shots_sheet_${t}.png" 3 520 \
    "${files[@]}"
done
