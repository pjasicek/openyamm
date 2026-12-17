#!/usr/bin/env bash
# post_build_su.sh <succubus tag>: the Succubus half of post_build_l4.sh (v7: only her base colour changed, the hair
# highlights): viewer, grip gate and close-ups, every gate, panel shots, panel_eval, check_viewer, grip verdict,
# texture_quality.
set -uo pipefail
st=$1
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; G=$R/claude_shared/gltf_venv/bin/python
S=$R/rob_succubus_claude
"$G" $S/scripts/viewer_wi.py $S/work/floor_$st.glb $st "$st-final" 2>&1 | tail -1
bash $S/scripts/grip_review.sh $S $st su_a_$st $S/export/rob_succubus.glb $S/export/rob_succubus_staff.glb Staff \
  "Succubus $st staff hand" > $S/review/grip_audit/review_$st.log 2>&1 &
bash $S/scripts/gates_all.sh $st > $S/work/gates_all_$st.log 2>&1 &
wait
bash $S/scripts/panel_shots.sh $S su_a_$st $S/review/shots_$st > $S/work/panel_shots_$st.log 2>&1
"$G" $S/scripts/panel_eval.py $S/work/wi_skirt_v3.glb $S/export/rob_succubus.glb > $S/work/panel_eval_$st.log 2>&1
cd /home/pjasicek/github/OpenYAMM
timeout 600 node level_generation/creatures/claude_shared/check_viewer.mjs \
  http://127.0.0.1:8912/level_generation/creatures/rob_succubus_claude/review/viewer/index.html 120 \
  > $S/review/check_viewer_$st.json 2>&1
echo "CHECKVIEWER exit $?"
python3 $S/scripts/grip_verdict.py $S/review/grip_audit/$st.json
echo POSTBUILD DONE
