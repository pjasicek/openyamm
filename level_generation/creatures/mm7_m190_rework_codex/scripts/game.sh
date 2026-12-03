#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
output="$p/review/game"
tools/run_game.sh --isolated arena-m190-pilot --world mm7 --map 7d05.blv --assets "$p/work/runtime_root" --warmup 1 --seconds 95 \
    --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set "debug.ai_arena_path=$output/arena.yml" \
    --set "debug.screenshot_tour_path=$output/tour.yml" > "$output/game.log" 2>&1
run=$(sed -n 's/^Isolated run: //p' "$output/game.log")
cp "$run/run.json" "$output/run.json"
cp "$run/game.log" "$output/engine.log"
