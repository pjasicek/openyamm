#!/usr/bin/env bash
# One native capture of the Talents page on the Command tab (a Summoner opens on it), with the phase-4 save and
# binary of build/tmp_summoner_command/ (the icons and talents.yml are data, read from assets_dev).
set -u
R=/home/pjasicek/github/OpenYAMM
T=$R/build/tmp_summoner_command
S=$R/level_generation/ui/command_talent_icons_20261211
mkdir -p "$S/captures"
OPENYAMM_GAME_BINARY=$T/bin/openyamm "$R/tools/heavy.sh" 6 "$R/tools/run_game.sh" --isolated command-talent-icons-1600x900 \
    --world mm6 --save "$T/saves/talents_summoner.oysav" --position -9728 -11319 161 --yaw-radians 4.758 \
    --pitch-degrees -4 --warmup 3 --seconds 60 --set video.window_mode=windowed --set video.resolution=1600x900 \
    --set debug.menu_input_tour_path=$S/scripts/tour_talents_command.yml --set debug.solo_hud=true \
    > "$S/raw/capture_run.log" 2>&1
echo "capture: $?"
