#!/usr/bin/env bash
# gates_all.sh <glb with .parts.npz beside it> <folder>: every gate of the final export, four independent rows side by side
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; V=$P/../claude_shared/gltf_venv/bin/python; W=$P/../opus_wave; G=$1; O=$2
(bash $P/scripts/gates_motion.sh 2.34 > $O/gates_final.txt 2>&1) &
(for a in "solegate $G" "anchor" "glovesize" "corpse" "bowcuts Attack" "bowcuts Death" "bowcuts Hit" "bowcuts Walk" "bowcuts Run" "bowcuts Fidget" "bowcuts Standing" "kneebow Attack" "gripcheck"; do set -- $a; echo "== $a"; $V $P/scripts/$1.py ${@:2} 2>&1 | grep -v "^parts" | tail -14; done > $O/own.txt) &
($V $W/leadg_loops.py $G > $O/loops.txt 2>&1; $V $W/leadg_flips.py $G 60 > $O/flips.txt 2>&1; $V $P/scripts/handover.py $G > $O/handover.txt 2>&1; $V $P/scripts/cords.py $G 13 27 .25 > $O/cords.txt 2>&1; $V $P/scripts/bands.py > $O/bands.txt 2>&1; $V $P/scripts/pocket.py $G hood > $O/pocket_hood.txt 2>&1; $V $P/scripts/linings.py 2>&1 | sed 's/np.float64//g' > $O/linings.txt) &
($V $P/scripts/through.py $G 2>&1 | grep -v -i warn > $O/through.txt) &
wait; echo GATES done >> $O/through.txt
