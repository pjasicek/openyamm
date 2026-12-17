#!/usr/bin/env bash
# Class info captures (private binary copy build/game/openyamm_class_info, through heavy.sh, silent):
#   bash captures.sh fixture                   saves the capture party (python3 -I make_fixture.py first)
#   bash captures.sh game 1920x1080 1440x1080  the in-game class view tours (make_tours.py)
#   bash captures.sh menu <ruleset> 1920x1080 1440x1080  the Choose Class tours (make_creation_tours.py)
set -uo pipefail
ROOT=/home/pjasicek/github/OpenYAMM
HERE=$ROOT/build/tmp_class_info
BINARY=$ROOT/build/game/openyamm_class_info
MODE="$1"
shift
if [ "$MODE" = "fixture" ]; then
    SDL_AUDIODRIVER=dummy "$ROOT/tools/heavy.sh" 6 "$BINARY" --headless-run-scenario "$HERE/fixture.yml" \
        --scenario-no-color > "$HERE/fixture.log" 2>&1
    echo "fixture exit $?"
    tail -5 "$HERE/fixture.log"
    exit 0
fi
if [ "$MODE" = "game" ]; then
    for size in "$@"; do
        SDL_AUDIODRIVER=dummy "$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated "class-info-$size" \
            --world mm6 --binary "$BINARY" --save "$HERE/class_info.oysav" \
            --warmup 3 --seconds 60 --set video.window_mode=windowed --set "video.resolution=$size" \
            --set "debug.menu_input_tour_path=$HERE/tour_$size.yml" > "$HERE/run_$size.log" 2>&1
        echo "run $size exit $?"
        grep -i "menu tour\|could not resolve\|error" "$HERE/run_$size.log" | tail -12
    done
    exit 0
fi
RULESET="$1"
shift
for size in "$@"; do
    SDL_AUDIODRIVER=dummy "$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated "class-info-menu-$RULESET-$size" \
        --world mm6 --menu --binary "$BINARY" \
        --warmup 3 --seconds 60 --set video.window_mode=windowed --set "video.resolution=$size" \
        --set debug.new_game_god_lich=false \
        --set "debug.menu_input_tour_path=$HERE/tour_creation_${RULESET}_$size.yml" \
        > "$HERE/run_menu_${RULESET}_$size.log" 2>&1
    echo "run $RULESET $size exit $?"
    grep -i "menu tour\|could not resolve\|error" "$HERE/run_menu_${RULESET}_$size.log" | tail -12
done
