#!/bin/bash
# Runs the native Mods page tour (mods_page_tour.yml) in an isolated game with its own copy of the tour's mods folder
# and a prepared MM7 save, so the Load screen has a save with mods. Captures go to captures/ beside this script.
# Usage: run_tour.sh <scratch folder for the mods copy>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native"
scratch=${1:?give a scratch folder}
mods="$scratch/tour_mods"
if [ ! -d "$mods" ]; then
    bash "$here/prepare_tour_mods.sh" "$mods"
fi
cd "$repo"
"$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated mods_page_tour --world mm7 --map out09.odm --menu \
    --mods "$mods" --seconds 120 --set video.vsync=true --set video.resolution="${RESOLUTION:-1600x900}" \
    --set debug.menu_input_tour_path="$here/${TOUR:-mods_page_tour.yml}"
