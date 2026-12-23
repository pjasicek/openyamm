#!/usr/bin/env bash
# Shots of the installed model in the game, before anything changes. The pirate's ingame.py uses tools/heavy.sh; the slot comes from heavy3.
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m464_opus
S=$R/level_generation/creatures/astra_prompts/lead_ingame.py
"$R/level_generation/creatures/opus_wave/heavy3.sh" 6 python3 "$S" "$P" before --world mm8 --ids 49,50,51
"$R/level_generation/creatures/opus_wave/heavy3.sh" 6 python3 "$S" "$P" before_fight --world mm8 --ids 49,50,51 --fight
