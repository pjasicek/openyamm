#!/usr/bin/env bash
# rebuild_all.sh: from the merged paint (work/repaint/paint_*.npz) to export/mm8_m444.glb, a candidate in the game, all gates and pictures; about 15 minutes. Installs nothing (install_all.sh does).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; L=$P/work/logs; H=$P/../opus_wave/heavy3.sh; V=$P/../claude_shared/gltf_venv/bin/python; mkdir -p $P/work/tmp
bash $H 8 bash $P/scripts/build.sh compose 2>&1 | grep "Error\|WROTE\|ledge\|cuffs\|brows"; bash $H 8 $V -W ignore -B $P/scripts/lods.py | tail -1
bash $P/scripts/reduce/final.sh final | tail -1; cp $P/work/reduce/cand/final/mm8_m444.glb $P/export/mm8_m444.glb      # the lighter LOD2 and shadow of 2026-12-24; without this line the heavier levels come back
bash $P/scripts/candidate.sh 2>&1 | tail -1; echo CANDIDATE
bash $P/scripts/final_gates.sh > $L/final.txt 2>&1; bash $P/scripts/any.sh bash $P/scripts/steps.sh "hand_gate.py" "armpit_gate.py" > $L/contacts.txt 2>&1; echo GATES
bash $P/scripts/stop_b_game.sh g3 > $L/stopb_game.txt 2>&1; python3 -B $P/scripts/ingame.py $P g3_ten --world mm8 --ids 34,35,36 --cand --face 750 2>&1 | grep exit; python3 $P/scripts/ten_steps.py g3_ten old_ten; echo GAME
bash $P/scripts/stop_b.sh > $L/stopb.txt 2>&1; echo DONE
