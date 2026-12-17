#!/usr/bin/env bash
# Lane L6: the prophet's far-LOD repair, viewer and shots from the export, install gates (after work_l6_final_sd.sh).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
T=c8653e63de0a47fdbc5429ed100811ae
while pgrep -f work_l6_final_sd.sh > /dev/null; do sleep 30; done
echo "== prophet lod"
bash $S/heavyslot.sh 16 bash $S/l6_lod.sh prophet 2>&1 | tail -4
echo "== prophet reshoot"
NOBUILD=1 bash $S/l6_reshoot.sh prophet $T a a a a a 2>&1 | tail -2
echo "== prophet gates"
bash $S/heavyslot.sh 16 bash $S/l6_gates.sh prophet $T
echo "exit"
