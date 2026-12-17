#!/usr/bin/env bash
# Death and corpse shots of every tier from the review viewer (the sword's carry -> lay in the fall and the laid sword
# in Dead), one sheet: review/sheet_<tag>_death.png. Usage: scripts/death_shots_pw.sh <tag>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
tag="$1"; S="$here/review/shots"; shots=()
for t in a b c; do
  url="http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/index.html?model=pw_${t}_$tag"
  timeout 300 node "$repo/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs" "$url" "$S" \
    ${t}_d35:Death:0.35:quarter:body ${t}_d55:Death:0.55:quarter:body ${t}_d75:Death:0.75:quarter:body \
    ${t}_dead_front:Dead:0.5:front:body ${t}_dead_right:Dead:0.5:right:body 2>&1 | tail -1
  shots+=("$S/${t}_d35.png" "$S/${t}_d55.png" "$S/${t}_d75.png" "$S/${t}_dead_front.png" "$S/${t}_dead_right.png")
done
python3 "$here/scripts/shot_sheet.py" "$here/review/sheet_${tag}_death.png" 5 380 "${shots[@]}"
