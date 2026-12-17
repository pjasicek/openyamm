#!/usr/bin/env bash
# Lane L6: crossbowman (LOD repair done in work_l6_final_sd.sh) and recruit: far-LOD repair (recruit), viewer and shots
# from the export, install gates. Waits for the sd and p runners.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
while pgrep -f work_l6_final_sd.sh > /dev/null; do sleep 30; done
echo "== crossbowman reshoot"
NOBUILD=1 bash $S/l6_reshoot.sh crossbowman bda5969569514413a3834b423d6eed3e "a b c" a b c abc 2>&1 | tail -2
echo "== crossbowman gates"
bash $S/heavyslot.sh 16 bash $S/l6_gates.sh crossbowman bda5969569514413a3834b423d6eed3e
while pgrep -f work_l6_final_p.sh > /dev/null; do sleep 30; done
echo "== recruit lod"
bash $S/heavyslot.sh 16 bash $S/l6_lod.sh recruit 2>&1 | tail -4
echo "== recruit reshoot"
NOBUILD=1 bash $S/l6_reshoot.sh recruit 76fda30d7d5c485abd574a6b70efa60c "a b c" a b c abc 2>&1 | tail -2
echo "== recruit gates"
bash $S/heavyslot.sh 16 bash $S/l6_gates.sh recruit 76fda30d7d5c485abd574a6b70efa60c
echo "exit"
