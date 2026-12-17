#!/usr/bin/env bash
# Lane L6: shared gates on the bases and the R-vs-base comparison for crossbowman, prophet and recruit (after their
# own gate runs).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
A=/home/pjasicek/github/OpenYAMM/assets_source/worlds
L=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa
echo "== crossbowman"
bash $S/heavyslot.sh 16 bash $S/l6_gates_base.sh crossbowman bda5969569514413a3834b423d6eed3e $A/mm7/models/mm7_m154.glb
while ! grep -q "^exit" $L/work_l6_final_p.log; do sleep 30; done
echo "== prophet"
bash $S/heavyslot.sh 16 bash $S/l6_gates_base.sh prophet c8653e63de0a47fdbc5429ed100811ae $A/mm7/models/mm7_m174.glb
while ! grep -q "^exit" $L/work_l6_final_rx.log; do sleep 30; done
echo "== recruit"
bash $S/heavyslot.sh 16 bash $S/l6_gates_base.sh recruit 76fda30d7d5c485abd574a6b70efa60c $A/mm7/models/mm7_m226.glb
echo "exit"
