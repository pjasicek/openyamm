#!/usr/bin/env bash
# Lane B2 (T->R): keep the installed T's review (viewer shots of every tier, its sheets, tiers_vs_maestro) under
# work/before_t2r/review/ before the R shots overwrite review/shots, and write one before sheet per family
# (work/before_t2r/before_sheet.png: a row per tier, standing front / quarter / right and the head quarter), the
# "before" side of the later before/after sheet at the same shot names.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
for f in "$@"; do
  p=$c/rob_${f}_claude
  b=$p/work/before_t2r/review
  mkdir -p "$b/shots"
  cp -p "$p"/review/shots/*.png "$b/shots/"
  cp -p "$p"/review/shots_sheet_*.png "$p/review/tiers_vs_maestro.png" "$b/"
  if [[ $f == bat ]]; then views=(fly_front fly_quarter fly_right head_quarter); else
    views=(standing_front standing_quarter standing_right head_quarter); fi
  files=()
  for t in a b c; do for v in "${views[@]}"; do files+=("$b/shots/${f}_${t}_${v}.png"); done; done
  python3 "$c/rise_of_baa/scripts/shots_sheet.py" "$p/work/before_t2r/before_sheet.png" 4 420 "${files[@]}"
done
