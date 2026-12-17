#!/usr/bin/env bash
# Backdrop captures for the Summoner HUD mockups: isolated runs, one after the other, each through tools/heavy.sh.
#   bash tours/run_captures.sh party:1600x900 solo:1800x900 mm9:1200x900 ...
# Writes bg/<kind>_<WxH>.jpg and bg/<kind>_hudoff_<WxH>.jpg (the PNGs stay in bg/raw/). Not run yet: on 2026-12-10
# heavy.sh never started a game (swap more than half used), so make_backdrops.py composited the backdrops instead.
set -euo pipefail
ROOT=/home/pjasicek/github/OpenYAMM
HERE=$ROOT/level_generation/ui/summoner_hud_20261210
FIVE=$ROOT/level_generation/ui/obsidian_curved_portraits_20260929/native/fixtures/five.oysav
CAMERA=(--position -9728 -11319 161 --yaw-radians 4.758 --pitch-degrees -4)
mkdir -p "$HERE/bg/raw"
for job in "$@"; do
    kind=${job%%:*}
    size=${job#*:}
    common=(--warmup 3 --seconds 30 --set video.window_mode=windowed --set "video.resolution=$size"
            --set "debug.menu_input_tour_path=$HERE/tours/$kind.yml")
    case $kind in
        party)
            "$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated "summoner-party-$size" --world mm6 \
                --map oute3.odm --save "$FIVE" "${CAMERA[@]}" "${common[@]}" ;;
        solo)
            "$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated "summoner-solo-$size" --world mm6 \
                --map oute3.odm "${CAMERA[@]}" "${common[@]}" --set debug.solo_hud=true ;;
        mm9)
            "$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated "summoner-mm9-$size" --world mm9 \
                --map sturmfordcity.blv --save "$FIVE" "${common[@]}" ;;
    esac
    for shot in $(ls "$HERE/bg/raw/"); do
        case $shot in
            *"${kind}_hudoff"*) convert "$HERE/bg/raw/$shot" -quality 92 "$HERE/bg/${kind}_hudoff_${size}.jpg" ;;
            *"${kind}"*) convert "$HERE/bg/raw/$shot" -quality 92 "$HERE/bg/${kind}_${size}.jpg" ;;
        esac
    done
    echo "captured ${kind} ${size}"
done
