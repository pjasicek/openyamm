#!/bin/bash
# Captures the title menu (menu_tour.yml) as captures/<name>.png at a window size, optionally with a development
# mount read in front of the assets (such as a folder holding the original engine/ui/menu/main_menu.yml).
# Usage: run_menu_tour.sh <name> <WIDTHxHEIGHT> [extra mount folder]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native"
name=${1:?give the capture name}
resolution=${2:?give the window size}
mount=()
if [ -n "${3:-}" ]; then
    mount=(--extra-mount "$3")
fi
cd "$repo"
"$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated "menu_$name" --world mm7 --menu "${mount[@]}" \
    --seconds 60 --set video.vsync=true --set video.resolution="$resolution" \
    --set debug.menu_input_tour_path="$here/menu_tour.yml"
mv "$here/captures/menu.png" "$here/captures/$name.png"
echo "$here/captures/$name.png"
