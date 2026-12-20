#!/usr/bin/env bash
# Checks Ysolde's portrait in the game: prepares a save with her recruited (prepare_recruit.yml, headless), then runs
# the desktop tour (tour.yml) on it with the example mod on, the HUD visible and vsync on. Shots go to
# output/bloodmoon_isle_portrait_tour/ (or the folder given as the first argument).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../../../../../.." && pwd)"
out="${1:-$repo/output/bloodmoon_isle_portrait_tour}"
mkdir -p "$out/prepared"

OPENYAMM_SCENARIO_SAVE_DIR="$out/prepared" "$repo/tools/heavy.sh" 6 timeout 600 "$repo/build/game/openyamm" \
    --headless-run-scenario "$here/prepare_recruit.yml" --scenario-no-color > "$out/prepare.log" 2>&1
save="$(find "$out/prepared" -name 'ysolde*' -type f | head -n 1)"
if [ -z "$save" ]; then
    echo "no save prepared: see $out/prepare.log" >&2
    exit 1
fi

{ echo "output_dir: $out"; cat "$here/tour.yml"; } > "$out/tour.yml"
SDL_AUDIODRIVER=dummy "$repo/tools/heavy.sh" 6 "$repo/tools/run_game.sh" --isolated bloodmoon_portrait_tour \
    --world mm7 --save "$save" --mods "$repo/examples/mods/bloodmoon_isle/mods" --seconds 40 \
    --set video.vsync=true --set debug.console=true --set "debug.menu_input_tour_path=$out/tour.yml"
ls "$out"/*.png
