#!/usr/bin/env bash
# final.sh: everything on one state: colours, model, cooked candidate, game pictures, textured boards, gates. Needs work/private_game (private_game.sh).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; I="python3 -B scripts/ingame.py $P"; W="--world mm8 --ids 154,155,156 --cand"
bash scripts/round.sh; ( bash scripts/stop_b.sh > work/logs/stop_b.txt 2>&1; bash scripts/final_gates.sh > work/logs/final_gates.txt 2>&1; ./py far_preview.py > work/logs/far.txt 2>&1 ) &
$I fight $W --fight | tail -1; $I corpse $W --corpse | tail -1; $I back $W --turn 180,180,180 | tail -1; $I face $W --face 160 | tail -1; $I look $W --look | tail -1; $I walk $W --gait walk --from 650 | tail -1; $I chase $W --gait chase | tail -1; $I facedark --world mm6 --spot dark --ids 154,155,156 --cand --face 160 | tail -1; wait; echo FINAL
