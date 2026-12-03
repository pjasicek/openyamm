#!/bin/bash
set -eu
proj=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$proj/../../.." && pwd)
arena="$proj/review/arena"
export TMPDIR="$proj/work/tmp"
mode=${1:?before or after}
assets="$proj/work/runtime_root"
"$repo/tools/run_game.sh" --isolated "arena-m372-female-$mode" --world mm7 --map 7d05.blv --assets "$assets" --warmup 1 --seconds 50 --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set "debug.ai_arena_path=$arena/arena.yml" --set "debug.screenshot_tour_path=$arena/$mode.yml" >"$arena/$mode.log" 2>&1
run=$(sed -n 's/^Isolated run: //p' "$arena/$mode.log")
cp "$run/run.json" "$arena/$mode-run.json"
rg -i 'screenshot|actor model load failed|missing.*model' "$run/game.log" >"$arena/$mode-game.log"
test "$(find "$arena/$mode" -name '*.png' | wc -l)" -eq 9
