#!/usr/bin/env bash
# Trial of sword_carry.py's corpse lay on the v4 seat GLBs (work/probe/pw<t>_carry_lay.glb): viewer copies
# pw_<t>_lay.glb and shots of Death and Dead per tier, one sheet. Usage: scripts/lay_try.sh
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
O="$here/review/shots_pre"; shots=()
for t in a b c; do
  cp "$here/work/probe/pw${t}_carry_lay.glb" "$here/review/viewer/pw_${t}_lay.glb"
  python3 "$here/scripts/manifest_add.py" "pw_${t}_lay.glb" "tier $t corpse lay trial"
  url="http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/index.html?model=pw_${t}_lay"
  timeout 300 node "$repo/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs" "$url" "$O" \
    lay_${t}_d3:Death:0.3:quarter:body lay_${t}_d5:Death:0.5:quarter:body lay_${t}_d7:Death:0.7:quarter:body \
    lay_${t}_dead:Dead:0.5:quarter:body lay_${t}_deadr:Dead:0.5:right:body 2>&1 | tail -1
  shots+=("$O/lay_${t}_d3.png" "$O/lay_${t}_d5.png" "$O/lay_${t}_d7.png" "$O/lay_${t}_dead.png" "$O/lay_${t}_deadr.png")
done
python3 "$here/scripts/shot_sheet.py" "$here/review/shots_pre/sheet_lay.png" 5 360 "${shots[@]}"
