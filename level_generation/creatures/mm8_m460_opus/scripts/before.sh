#!/usr/bin/env bash
# before.sh : the installed model in the game before anything changes, standing and fighting (review/ingame/before*)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m460_opus
python3 $C/astra_prompts/lead_ingame.py $P before --world mm8 --ids 46,47,48
python3 $C/astra_prompts/lead_ingame.py $P before_fight --world mm8 --ids 46,47,48 --fight
ls $P/review/ingame/before $P/review/ingame/before_fight
