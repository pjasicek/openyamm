#!/bin/bash
# Runs the EF-A tour (mods_preview_tour.yml) in an isolated game with a mods folder of its own (prepare_preview_mods.sh).
# The game starts from a save made first without mods, so that no headless preparation with the mods folder runs
# before the tour: that would put the interrupted update right before the Mods page could tell it.
# Captures go to captures/ beside this script.
# Usage: run_preview_tour.sh <scratch folder>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native/ef_a"
scratch=${1:?give a scratch folder}
mods="$scratch/preview_mods"
bash "$here/prepare_preview_mods.sh" "$mods"
cd "$repo"
prepared=$("$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated mods_preview_save --world mm7 --map out09.odm \
    --menu --prepare-only)
run=$(printf '%s\n' "$prepared" | sed -n 's/^Isolated run: //p')
cp "$run/prepared/autosave.oysav" "$scratch/start.oysav"
"$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated mods_preview_tour --world mm7 --save "$scratch/start.oysav" \
    --menu --mods "$mods" --seconds 90 --set video.vsync=true --set video.resolution="${RESOLUTION:-1600x900}" \
    --set debug.menu_input_tour_path="$here/mods_preview_tour.yml"
