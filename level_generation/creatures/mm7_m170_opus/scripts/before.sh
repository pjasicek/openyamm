#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/work/tmp; mkdir -p "$TMPDIR"
set -e
/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/heavy3.sh 6 python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/astra_prompts/lead_ingame.py /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus before --world mm7 --ids 214,215,216
/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/heavy3.sh 6 python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/astra_prompts/lead_ingame.py /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus before_fight --world mm7 --ids 214,215,216 --fight
