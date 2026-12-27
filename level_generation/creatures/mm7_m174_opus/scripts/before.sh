#!/usr/bin/env bash
# before.sh : the installed model in the game before anything changes, standing and fighting (review/ingame/before*). Refuses to overwrite.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m174_opus
[[ -e $P/review/ingame/before/01-close.png ]] && { echo "already there, not overwritten"; exit 1; }
python3 $C/astra_prompts/lead_ingame.py $P before --world mm7 --ids 217,218,219
python3 $C/astra_prompts/lead_ingame.py $P before_fight --world mm7 --ids 217,218,219 --fight
