#!/usr/bin/env bash
# seven.sh: after "go on": the whole model again with the changes of the seven points, on this PC, then gates and the pictures to look at before the freeze.
P=$(dirname "$(dirname "$(realpath "$0")")"); S=$P/scripts; PY=$P/../claude_shared/gltf_venv/bin/python; export PYTHONDONTWRITEBYTECODE=1
bash $S/s_body.sh | tail -4 && bash $S/s_skin.sh | tail -3 && bash $S/run.sh "top.py" "skirt.py" "hair.py" "staff.py" | tail -4 && bash $S/s_low.sh | tail -4 && bash $S/run.sh "all.py view skin top skirt hair staff" | tail -2 && bash $S/cl.sh && $PY $S/gate.py && $PY $S/look_gate.py 20 10
bash $S/checks.sh | tail -40
bash $S/fl.sh grip "Standing:front@R:f0:.26" "Standing:left@R:f0:.26" "Standing:tqr@R:f0:.26" "Strike:front@R:f17:.26" "Strike:left@R:f17:.26" "Strike:right@R:f17:.26" "Cast:front@R:f19:.26" "Cast:right@R:f19:.26" "Cast:tqr@R:f19:.26" res=640; python3 $S/mont.py $P/work/tmp/grip.png 640 3
bash $S/stop_a2.sh
bash $S/fl.sh arm "Strike:front:9,11,13,16,19:.9" "Strike:tqr:9,11,13,16,19:.9" "Cast:front:15,17,19,21,24:.9" "Cast:tqr:15,17,19,21,24:.9" res=480
bash $S/fl.sh hem "Death:180/12@S:42,46,50,58:2.2" "Death:135/12@S:42,46,50,58:2.2" "Death:225/20@S:42,46,50,58:2.2" "Death:180/45@S:42,46,50,58:2.2" res=520
