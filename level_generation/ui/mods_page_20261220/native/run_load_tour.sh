#!/bin/bash
# Runs mods_load_tour.yml: a save made by run_tour.sh's game (Bloodmoon Isle and the lantern on) with the lantern
# off. Usage: run_load_tour.sh <the same scratch folder> <save made by run_tour.sh's preparation (autosave.oysav)>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native"
scratch=${1:?give the scratch folder}
save=${2:?give the save}
mods="$scratch/tour_mods_lantern_off"
if [ ! -d "$mods" ]; then
    bash "$here/prepare_tour_mods.sh" "$mods"
    printf 'format: 1\nenabled: [bloodmoon_isle]\n' > "$mods/enabled.yml"
fi
cd "$repo"
"$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated mods_load_tour --world mm7 --save "$save" --menu \
    --mods "$mods" --seconds 120 --set video.vsync=true --set video.resolution="${RESOLUTION:-1600x900}" \
    --set debug.menu_input_tour_path="$here/mods_load_tour.yml"
