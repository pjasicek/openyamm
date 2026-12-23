#!/usr/bin/env bash
# The installed model in the game before the change: standing, fight, looks.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for x in "before" "before_fight --fight" "before_look --look"; do
  $C/opus_wave/heavy3.sh 2 python3 $C/astra_prompts/lead_ingame.py $C/mm8_m620_opus $x --world mm8 --ids 166,167,168
done
