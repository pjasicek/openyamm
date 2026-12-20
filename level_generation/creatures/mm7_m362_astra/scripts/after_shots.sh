#!/bin/bash
# After shots of the installed mm7_m362 (all nine looks, LOD2, LOD3, fight, head turn).
set -u
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/mm7_m362_astra
L=$R/level_generation/creatures/astra_prompts/lead_ingame.py
cd "$R"
python3 "$L" "$P" after_a --world mm7 --ids 367,368,369; echo "after_a exit $?"
python3 "$L" "$P" after_b --world mm7 --ids 370,371,372; echo "after_b exit $?"
python3 "$L" "$P" after_c --world mm7 --ids 373,374,375; echo "after_c exit $?"
python3 "$L" "$P" after_lod2 --world mm7 --ids 367,371,375 --lod 2; echo "after_lod2 exit $?"
python3 "$L" "$P" after_lod3 --world mm7 --ids 367,371,375 --lod 3; echo "after_lod3 exit $?"
python3 "$L" "$P" after_fight --world mm7 --ids 367,371,375 --fight; echo "after_fight exit $?"
python3 "$L" "$P" after_look --world mm7 --ids 367,371,375 --look; echo "after_look exit $?"
echo AFTER_DONE
