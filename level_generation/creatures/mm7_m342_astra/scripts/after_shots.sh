#!/bin/bash
# Lead: in-game shots of the installed m342 after the install (same staging as before_shots.sh), plus one Xeen row.
set -u
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/mm7_m342_astra
L=$R/level_generation/creatures/astra_prompts/lead_ingame.py
cd "$R"
python3 "$L" "$P" after_a --world mm7 --ids 349,350,351
python3 "$L" "$P" after_b --world mm7 --ids 352,353,354
python3 "$L" "$P" after_c --world mm7 --ids 355,356,357
python3 "$L" "$P" after_fight --world mm7 --ids 349,350,351 --fight
python3 "$L" "$P" after_look --world mm7 --ids 349,353,357 --look
python3 "$L" "$P" after_lod2 --world mm7 --ids 349,353,357 --lod 2
python3 "$L" "$P" after_lod3 --world mm7 --ids 349,353,357 --lod 3
python3 "$P/scripts/lead_ingame_xeen.py" "$P" after_xeen --world xeen --ids 11904,11906
echo AFTER_SHOTS_DONE
