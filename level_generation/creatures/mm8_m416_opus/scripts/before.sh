#!/usr/bin/env bash
# The installed model in the game, before anything changes.
R=/home/pjasicek/github/OpenYAMM; P=level_generation/creatures/mm8_m416_opus
cd $R
python3 level_generation/creatures/astra_prompts/lead_ingame.py $P before --world mm8 --ids 13,14,15; echo "before $?"
python3 level_generation/creatures/astra_prompts/lead_ingame.py $P before_fight --world mm8 --ids 13,14,15 --fight; echo "fight $?"
