#!/usr/bin/env bash
# leadj_before.sh: "before" pictures of lead J's five characters with the installed models (one game at a time)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; W=$C/opus_wave/wave_heavy.sh
r() { LOCAL=1 $W j 6 python3 $C/astra_prompts/lead_ingame.py $C/$1_opus "$2" --world $3 --ids $4 "${@:5}"; }
r mm8_m488 before mm8 67,68,69 --size 1.2
r mm8_m488 before_fight mm8 67,68,69 --size 1.2 --fight
r mm6_min1 before mm6 580,581,582 --size 1.2
r mm6_min1 before_fight mm6 580,581,582 --size 1.2 --fight
r mm7_m286 before mm7 301,302,303 --size 2
r mm7_m286 before_fight mm7 301,302,303 --size 2 --fight
r mm8_m484 before mm8 64,65,66 --size 1.6
r mm8_m484 before_fight mm8 64,65,66 --size 1.6 --fight
r mm8_m576 before mm8 133,134,135 --size 1.2
r mm8_m576 before_fight mm8 133,134,135 --size 1.2 --fight
echo finished
