#!/usr/bin/env bash
# before.sh : the installed model in the game before anything changes, standing and fighting (review/ingame/before*)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m472_opus
python3 $C/astra_prompts/lead_ingame.py $P before --world mm8 --ids 55,56,57
python3 $C/astra_prompts/lead_ingame.py $P before_fight --world mm8 --ids 55,56,57 --fight
ls $P/review/ingame/before $P/review/ingame/before_fight
