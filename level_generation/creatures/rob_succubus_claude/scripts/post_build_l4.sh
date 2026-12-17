#!/usr/bin/env bash
# post_build_l4.sh <witch tag> <succubus tag>: the checks after a Witch + Succubus build (2026-12-11): viewers, grip gate
# and close-ups, every gate (gates_all.sh), panel shots, panel_eval against the pre-fix builds, check_viewer.
set -uo pipefail
wt=$1; st=$2
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; G=$R/claude_shared/gltf_venv/bin/python
W=$R/rob_witch_claude; S=$R/rob_succubus_claude
"$G" $W/scripts/viewer_wi.py $W/work/floor_$wt.glb $wt "$wt-final" 2>&1 | tail -1
"$G" $S/scripts/viewer_wi.py $S/work/floor_$st.glb $st "$st-final" 2>&1 | tail -1
bash $S/scripts/grip_review.sh $W $wt wi_a_$wt $W/export/rob_witch.glb $W/export/rob_witch_wand.glb Wand \
  "Witch A $wt wand hand" > $W/review/grip_audit/review_$wt.log 2>&1 &
bash $S/scripts/grip_review.sh $S $st su_a_$st $S/export/rob_succubus.glb $S/export/rob_succubus_staff.glb Staff \
  "Succubus $st staff hand" > $S/review/grip_audit/review_$st.log 2>&1 &
bash $W/scripts/gates_all.sh $wt > $W/work/gates_all_$wt.log 2>&1 &
bash $S/scripts/gates_all.sh $st > $S/work/gates_all_$st.log 2>&1 &
wait
bash $S/scripts/panel_shots.sh $W wi_a_$wt $W/review/shots_$wt > $W/work/panel_shots_$wt.log 2>&1
bash $S/scripts/panel_shots.sh $S su_a_$st $S/review/shots_$st > $S/work/panel_shots_$st.log 2>&1
"$G" $S/scripts/panel_eval.py $W/work/wi_skirt_v5.glb $W/export/rob_witch.glb > $W/work/panel_eval_$wt.log 2>&1 &
"$G" $S/scripts/panel_eval.py $S/work/wi_skirt_v3.glb $S/export/rob_succubus.glb > $S/work/panel_eval_$st.log 2>&1 &
wait
cd /home/pjasicek/github/OpenYAMM
for p in rob_witch_claude:$wt rob_succubus_claude:$st; do
  d=${p%%:*}; t=${p##*:}
  timeout 600 node level_generation/creatures/claude_shared/check_viewer.mjs \
    http://127.0.0.1:8912/level_generation/creatures/$d/review/viewer/index.html 120 > $R/$d/review/check_viewer_$t.json 2>&1
  echo "CHECKVIEWER $d exit $?"
done
python3 $S/scripts/grip_verdict.py $W/review/grip_audit/$wt.json
python3 $S/scripts/grip_verdict.py $S/review/grip_audit/$st.json
echo POSTBUILD DONE
