#!/usr/bin/env bash
# Runs one isolated menu tour at 1600x900 with the private binary copy build/game/openyamm_summoner_class (the game
# starts at its title screen; the tour clicks through New Game).
#   bash capture_menu.sh <run name> <absolute tour yml>
set -uo pipefail
ROOT=/home/pjasicek/github/OpenYAMM
HERE=$ROOT/build/tmp_summoner_presentation/class_picture
NAME="$1"
TOUR="$2"
"$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated "summoner-class-$NAME" --world mm6 --menu \
    --binary "$ROOT/build/game/openyamm_summoner_class" \
    --warmup 3 --seconds 60 --set video.window_mode=windowed --set video.resolution=1600x900 --set debug.new_game_god_lich=false \
    --set "debug.menu_input_tour_path=$TOUR" > "$HERE/run_$NAME.log" 2>&1
echo "run $NAME exit $?"
grep -i "menu tour\|could not resolve\|error" "$HERE/run_$NAME.log" | tail -20
