#!/usr/bin/env bash
# One capture job of jobs.txt: capture.sh <name> <menu|plain|pets|five> <WxH> <touch 0|1>
set -uo pipefail
ROOT=/home/pjasicek/github/OpenYAMM; N=$ROOT/level_generation/ui/party_of_six_20261218/native
mkdir -p "$N/captures/$1"
case $2 in
    menu) from=(--menu) ;;
    five) from=(--save "$ROOT/level_generation/ui/obsidian_curved_portraits_20260929/native/fixtures/five.oysav") ;;
    *) from=(--save "$N/fixtures/$2/autosave.oysav") ;;
esac
OPENYAMM_TOUCH_LAYOUT=$4 SDL_AUDIODRIVER=dummy "$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated "party6-$1" \
    --world mm6 --binary "$ROOT/build/game/openyamm_party6" "${from[@]}" --warmup 3 --seconds 90 --set video.window_mode=windowed --set debug.new_game_god_lich=false --set "video.resolution=$3" \
    --set "debug.menu_input_tour_path=$N/tours/$1.yml" > "$N/logs/$1.log" 2>&1
echo "capture $1 exit $? images $(ls "$N/captures/$1" | wc -l)"
