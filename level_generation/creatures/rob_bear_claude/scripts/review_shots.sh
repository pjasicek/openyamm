#!/usr/bin/env bash
# Viewer shots of export/rob_bear.glb (ORCHESTRATOR §4.8): manifest (atomic), check_viewer.mjs, then shots through
# tools/run_creature_review.py (headless Chrome; the tool's helper exits with it) into review/shots. The tool needs a
# static server on the repository root: this script starts one and kills it on every exit (normal end, error, signal).
# Usage: review_shots.sh <revision>
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude; repo=/home/pjasicek/github/OpenYAMM
REV=$1; PORT=${PORT:-8963}
python3 "$n/scripts/make_viewer_manifest.py" "$REV" "bear=Brown bear (rob_bear $REV, one look)=$n/export/rob_bear.glb"
timeout 1800 python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$repo" > /dev/null 2>&1 &
SERVER=$!
trap 'kill "$SERVER" 2>/dev/null || true' EXIT
trap 'exit 130' INT TERM HUP
sleep 1
python3 "$repo/tools/run_creature_review.py" --project "$n" --token "$(cat "$n/token")" --port "$PORT" check \
  > "$n/review/check_viewer_$REV.json" 2>&1 && echo "CHECK_VIEWER exit 0" || { echo "CHECK_VIEWER FAILED"; cat "$n/review/check_viewer_$REV.json"; exit 1; }
shots=(
  st_front:Standing:0:front:body st_quarter:Standing:0:quarter:body st_right:Standing:0:right:body
  st_back:Standing:0:back:body st_rear:Standing:0:rear:body
  head_quarter:Standing:0:quarter:head head_front:Standing:0:front:head head_right:Standing:0:right:head
  feet_quarter:Standing:0:quarter:feet
  walk_0:Walking:0:right:body walk_1:Walking:0.146:right:body walk_2:Walking:0.292:right:body walk_3:Walking:0.438:right:body
  walk_q:Walking:0.2:quarter:body
  run_0:Running:0:right:body run_1:Running:0.115:right:body run_2:Running:0.229:right:body run_3:Running:0.344:right:body
  run_q:Running:0.2:quarter:body
  att_0:AttackMelee:0.3:quarter:body att_1:AttackMelee:0.45:quarter:body att_2:AttackMelee:0.58:quarter:body
  att_f:AttackMelee:0.3:front:body
  fid_0:Fidget:1.0:quarter:body hit_0:Hit:0.1:quarter:body hit_1:Hit:0.25:right:body
  die_0:Death:0.3:quarter:body die_1:Death:0.7:quarter:body die_2:Death:1.1:quarter:body dead_q:Dead:0:quarter:body
  dead_top:Dead:0:front:body
)
python3 "$repo/tools/run_creature_review.py" --project "$n" --token "$(cat "$n/token")" --port "$PORT" shots "${shots[@]}" | tail -3
ls "$n/review/shots" | wc -l
