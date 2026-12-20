#!/bin/bash
# Lead: in-game shots of the installed m342 before anything changes (ORCHESTRATOR step 0.4).
set -u
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/mm7_m342_astra
L=$R/level_generation/creatures/astra_prompts/lead_ingame.py
cd "$R"
python3 "$L" "$P" before_a --world mm7 --ids 349,350,351
python3 "$L" "$P" before_b --world mm7 --ids 352,353,354
python3 "$L" "$P" before_c --world mm7 --ids 355,356,357
python3 "$L" "$P" before_fight --world mm7 --ids 349,350,351 --fight
python3 "$L" "$P" before_look --world mm7 --ids 349,353,357 --look
python3 "$L" "$P" before_lod2 --world mm7 --ids 349,353,357 --lod 2
echo BEFORE_SHOTS_DONE
