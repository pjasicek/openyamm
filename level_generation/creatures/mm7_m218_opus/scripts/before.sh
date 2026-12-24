#!/usr/bin/env bash
# The installed model in the game, for comparison: still shots, then the fight.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
python3 $C/astra_prompts/lead_ingame.py $C/mm7_m218_opus before --world mm7 --ids 250,251,252 || exit 1
python3 $C/astra_prompts/lead_ingame.py $C/mm7_m218_opus before_fight --world mm7 --ids 250,251,252 --fight
