#!/usr/bin/env bash
# leadh_before.sh: "before" pictures of lead H's five characters with the installed models (one game at a time)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; W=$C/opus_wave/wave_heavy.sh
r() { LOCAL=1 WAVE_HEAVY= $W h 6 python3 $C/astra_prompts/lead_ingame.py $C/$1_opus "$2" --world $3 --ids $4 ${5:-}  ${6:-} ${7:-}; }
r mm8_ratman before mm8 37,38,39
r mm8_ratman before_fight mm8 37,38,39 --fight
r mm8_m604 before mm8 154,155,156 --size 1.6
r mm8_m604 before_fight mm8 154,155,156 --size 1.6 --fight
r mm7_m254 before mm7 277,278,279 --size 1.6
r mm7_m254 before_fight mm7 277,278,279 --size 1.6 --fight
r mm8_m612 before mm8 160,161,162
r mm8_m612 before_fight mm8 160,161,162 --fight
r mm8_m520 before mm8 91,92,93 --size 2
r mm8_m520 before_fight mm8 91,92,93 --size 2 --fight
echo finished
