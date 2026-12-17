#!/usr/bin/env bash
# check_viewer on the Fallen Angel viewer, then viewer shots and the sheet review/sheet_a_v1b.png.
set -uo pipefail
F=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
tok=2b4897b03dec49d4a1909dbc519ef79a
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$F" --token $tok check > "$F/work/check_viewer_v1b.json" 2>&1
echo "check exit $? $(grep -E '"switched"|"consoleErrors"' "$F/work/check_viewer_v1b.json" | tr -d '\n ')"
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/scripts/shots.sh "$F" $tok a v1b \
  sf:Standing:0:front:body sq:Standing:0.6:quarter:body sb:Standing:0:back:body hd:Standing:0:quarter:head \
  wk:Walking:0.4:right:body at:Attack:1.1:quarter:body hi:Hit:0.3:quarter:body fi:Fidget:1.0:front:body \
  d1:Death:0.8:right:body d2:Death:1.63:quarter:body dd:Dead:0.5:quarter:body dr:Dead:0.5:right:body
