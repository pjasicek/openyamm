#!/usr/bin/env bash
# Party and solo captures of the minimap cluster (issue #94) in isolated 1600 x 900 runs, one after the other.
set -euo pipefail
ROOT=/home/pjasicek/github/OpenYAMM
HERE=$ROOT/level_generation/ui/compact_status_20261207/native
mkdir -p "$HERE/captures"
"$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated compact-status-party --world mm6 --map oute3.odm \
    --warmup 3 --seconds 60 --set "debug.menu_input_tour_path=$HERE/party_tour.yml"
"$ROOT/tools/heavy.sh" 6 "$ROOT/tools/run_game.sh" --isolated compact-status-solo --world mm6 --map oute3.odm \
    --warmup 3 --seconds 40 --set "debug.menu_input_tour_path=$HERE/solo_tour.yml" --set debug.solo_hud=true
ls -la "$HERE/captures"
