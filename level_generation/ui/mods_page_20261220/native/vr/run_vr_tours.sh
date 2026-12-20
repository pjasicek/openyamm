#!/bin/bash
# Runs the VR tours in isolated games. A save is made with the lantern 1.2.0 on (prepare_vr_mods.sh); the first tour
# (vr_mods_tour.yml) shows what a removal and an update of 1.2.0 say about that save, updates to 1.3.0 and installs
# 1.4.0 from the console, which keeps 1.2.0 in mods/.archive; the second (vr_load_tour.yml) starts with the mods
# folder the first one left and restores 1.2.0 for the save from the Load screen. Captures go to captures/.
# Usage: run_vr_tours.sh <new scratch folder>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native/vr"
scratch=${1:?give a new scratch folder}
bash "$here/prepare_vr_mods.sh" "$scratch"
cd "$repo"
prepared=$("$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated vr_save --world mm7 --map out09.odm \
    --mods "$scratch/mods" --prepare-only)
run=$(printf '%s\n' "$prepared" | sed -n 's/^Isolated run: //p')
cp "$run/prepared/autosave.oysav" "$scratch/lantern_1.2.0.oysav"
sed -e "s|@LANTERN_1_4@|$scratch/lantern_1.4.0/fc_lantern|" -e "s|@CAPTURES@|$here/captures|" \
    "$here/vr_mods_tour.yml" > "$scratch/vr_mods_tour.yml"
sed -e "s|@CAPTURES@|$here/captures|" "$here/vr_load_tour.yml" > "$scratch/vr_load_tour.yml"
first=$("$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated vr_mods_tour --world mm7 \
    --save "$scratch/lantern_1.2.0.oysav" --menu --mods "$scratch/mods" --seconds 120 --set video.vsync=true \
    --set video.resolution="${RESOLUTION:-1600x900}" --set debug.menu_input_tour_path="$scratch/vr_mods_tour.yml")
printf '%s\n' "$first"
firstRun=$(printf '%s\n' "$first" | sed -n 's/^Isolated run: //p')
cp -r "$firstRun/mods" "$scratch/mods_after_update"
find "$scratch/mods_after_update" -maxdepth 4 -name mod.yml -printf '%h\n' | sort
second=$("$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated vr_load_tour --world mm7 \
    --save "$scratch/lantern_1.2.0.oysav" --menu --mods "$scratch/mods_after_update" --seconds 120 \
    --set video.vsync=true --set video.resolution="${RESOLUTION:-1600x900}" \
    --set debug.menu_input_tour_path="$scratch/vr_load_tour.yml")
printf '%s\n' "$second"
secondRun=$(printf '%s\n' "$second" | sed -n 's/^Isolated run: //p')
find "$secondRun/mods" -maxdepth 4 -name mod.yml -printf '%h\n' | sort
grep -h '^version' "$secondRun/mods/fc_lantern/mod.yml" "$secondRun/mods/.previous/fc_lantern/mod.yml"
cat "$secondRun/mods/enabled.yml"
