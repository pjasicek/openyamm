#!/bin/bash
# Runs the Browse tab tour in an isolated game with a mods folder of its own. Captures go to captures/ beside this
# script.
#   run_browse_tour.sh <scratch folder>           mods_browse_tour.yml against the live registry, an empty mods folder
#                                                 (the example mod installs fresh)
#   run_browse_tour.sh <scratch folder> comments  mods_browse_comments_tour.yml offline, from a prepared registry cache
#                                                 with made-up comments (prepare_browse_cache.py)
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native"
scratch=${1:?give a scratch folder}
mode=${2:-live}
mods="$scratch/browse_mods_$mode"
if [ -e "$mods" ]; then
    echo "$mods exists: give a fresh scratch folder" >&2
    exit 1
fi
mkdir -p "$mods"
printf 'format: 1\nenabled: []\n' > "$mods/enabled.yml"
tour="$here/mods_browse_tour.yml"
if [ "$mode" = comments ]; then
    python3 -I "$here/prepare_browse_cache.py" "$mods"
    tour="$here/mods_browse_comments_tour.yml"
fi
cd "$repo"
"$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated "mods_browse_$mode" --world mm7 --map out09.odm --menu \
    --mods "$mods" --seconds 150 --set video.vsync=true --set video.resolution="${RESOLUTION:-1600x900}" \
    --set debug.menu_input_tour_path="$tour"
