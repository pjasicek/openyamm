#!/bin/bash
# Runs the EF2-L tour in an isolated game: a save is made with the lantern 1.2.0 on (prepare_ef2l_mods.sh), then the
# Mods page shows the install question of a ZIP whose id enabled.yml lists, and of the lantern's Update.
# Captures go to captures/.
# Usage: run_ef2l_tour.sh <new scratch folder>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native/ef2_l"
scratch=${1:?give a new scratch folder}
bash "$here/prepare_ef2l_mods.sh" "$scratch"
mkdir -p "$here/captures"
cd "$repo"
prepared=$("$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated ef2l_save --world mm7 --map out09.odm \
    --mods "$scratch/mods" --prepare-only)
run=$(printf '%s\n' "$prepared" | sed -n 's/^Isolated run: //p')
cp "$run/prepared/autosave.oysav" "$scratch/lantern_1.2.0.oysav"
sed -e "s|@CAPTURES@|$here/captures|" "$here/ef2l_install_tour.yml" > "$scratch/ef2l_install_tour.yml"
"$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated ef2l_install_tour --world mm7 \
    --save "$scratch/lantern_1.2.0.oysav" --menu --mods "$scratch/mods" --seconds 90 --set video.vsync=true \
    --set video.resolution="${RESOLUTION:-1600x900}" --set debug.menu_input_tour_path="$scratch/ef2l_install_tour.yml"
