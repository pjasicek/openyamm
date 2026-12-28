#!/usr/bin/env bash
# leadf_before.sh: "before" pictures of lead F's five characters with the installed models (one game at a time)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$C/astra_prompts/lead_ingame.py
r() { python3 $L $C/$1_astra "$2" --world $3 --ids $4 "${@:5}"; }
r mm6_mer1 before mm6 577,578,579
r mm6_mer1 before_fight mm6 577,578,579 --fight
r mm7_m470 before mm7 454,455,456
r mm7_m470 before_fight mm7 454,455,456 --fight
r mm7_m430 before mm7 421,422,423
r mm7_m430 before_fight mm7 421,422,423 --fight
r mm7_m438 before mm7 427,428,429
r mm7_m438 before_fight mm7 427,428,429 --fight
r mm8_m440 before mm8 31,32,33 --size 1.6
r mm8_m440 before_fight mm8 31,32,33 --size 1.6 --fight
