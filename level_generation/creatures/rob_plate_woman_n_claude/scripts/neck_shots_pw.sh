#!/usr/bin/env bash
# Tier C's neck under the closed helm through the clips (v8 neck tuck check): head framing from the back, left and
# quarter at stand, walk, run, swing, fidget and hit, one sheet review/sheet_<tag>_c_neck.png. Needs the review viewer
# (viewer_pw.py <tag>) on 127.0.0.1:8912. Usage: scripts/neck_shots_pw.sh <tag>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
tag="$1"; S="$here/review/shots"; mkdir -p "$S"
url="http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/index.html?model=pw_c_$tag"
specs=(cn_stand_back:Standing:0:back:head cn_stand_left:Standing:0:left:head cn_walk_back:Walking:0.5:back:head
       cn_run_back:Running:0.3:back:body cn_att_back:AttackMelee:0.45:back:body cn_att_left:AttackMelee:0.25:left:body
       cn_fidget_back:Fidget:2.0:back:head cn_hit_back:Hit:0.4:back:body)
timeout 600 node "$repo/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs" "$url" "$S" "${specs[@]}" 2>&1 | tail -1
files=(); for s in "${specs[@]}"; do files+=("$S/${s%%:*}.png"); done
python3 "$here/scripts/shot_sheet.py" "$here/review/sheet_${tag}_c_neck.png" 4 460 "${files[@]}"
