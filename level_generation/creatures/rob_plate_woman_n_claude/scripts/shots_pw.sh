#!/usr/bin/env bash
# Review-viewer shots of one tier (review/viewer, served on 127.0.0.1:8912; mm8_m424_claude/scripts/viewer_shots.mjs),
# a body sheet and a close-up sheet, and the value check against Maestro's stand views (value_vs_maestro.py, copied
# from rob_crusader_claude: our vm_<t>_* shots against rise_of_baa/native/<set>/stand).
# Usage: scripts/shots_pw.sh <tier a|b|c> <tag>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
t="$1"; tag="$2"; S="$here/review/shots"; mkdir -p "$S"
declare -A SET=([a]=xm1055 [b]=xm1056 [c]=xm1057)
url="http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/index.html?model=pw_${t}_$tag"
timeout 900 node "$repo/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs" "$url" "$S" \
  ${t}_stand_front:Standing:0:front:body ${t}_stand_quarter:Standing:0:quarter:body ${t}_stand_back:Standing:0:back:body \
  ${t}_stand_right:Standing:0:right:body ${t}_walk:Walking:0.5:quarter:body ${t}_run:Running:0.3:quarter:body \
  ${t}_attack_raise:AttackMelee:0.25:quarter:body ${t}_attack:AttackMelee:0.45:quarter:body \
  ${t}_attack_end:AttackMelee:0.65:right:body ${t}_fidget:Fidget:2.0:quarter:body ${t}_hit:Hit:0.4:quarter:body \
  ${t}_die:Death:0.6:quarter:body ${t}_dead:Dead:0.5:quarter:body \
  ${t}_head_front:Standing:0:front:head ${t}_head_quarter:Standing:0:quarter:head ${t}_head_left:Standing:0:left:head \
  ${t}_head_back:Standing:0:back:head ${t}_arms:Standing:0:quarter:arms ${t}_skirt:Walking:0.5:front:skirt \
  ${t}_feet:Standing:0:quarter:feet \
  vm_${t}_front:Standing:0:front:body vm_${t}_quarter:Standing:0:quarter:body vm_${t}_right:Standing:0:right:body \
  vm_${t}_rear:Standing:0:rear:body vm_${t}_back:Standing:0:back:body 2>&1 | tail -1
python3 "$here/scripts/shot_sheet.py" "$here/review/sheet_${tag}_$t.png" 5 420 \
  $S/${t}_stand_front.png $S/${t}_stand_quarter.png $S/${t}_stand_back.png $S/${t}_stand_right.png $S/${t}_walk.png \
  $S/${t}_run.png $S/${t}_attack_raise.png $S/${t}_attack.png $S/${t}_attack_end.png $S/${t}_fidget.png \
  $S/${t}_hit.png $S/${t}_die.png $S/${t}_dead.png
python3 "$here/scripts/shot_sheet.py" "$here/review/sheet_${tag}_${t}_close.png" 4 460 \
  $S/${t}_head_front.png $S/${t}_head_quarter.png $S/${t}_head_left.png $S/${t}_head_back.png $S/${t}_arms.png \
  $S/${t}_skirt.png $S/${t}_feet.png
python3 "$here/scripts/value_vs_maestro.py" "${SET[$t]}" "$t" 2>&1 | tail -6
