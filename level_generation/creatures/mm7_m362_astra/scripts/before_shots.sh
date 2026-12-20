#!/bin/bash
# Before shots of the installed mm7_m362 (all nine looks, fight, head turn).
set -u
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/mm7_m362_astra
L=$R/level_generation/creatures/astra_prompts/lead_ingame.py
cd "$R"
python3 "$L" "$P" before_a --world mm7 --ids 367,368,369
python3 "$L" "$P" before_b --world mm7 --ids 370,371,372
python3 "$L" "$P" before_c --world mm7 --ids 373,374,375
python3 "$L" "$P" before_fight --world mm7 --ids 367,371,375 --fight
python3 "$L" "$P" before_look --world mm7 --ids 367,371,375 --look
echo BEFORE_DONE
