#!/usr/bin/env bash
# Called through a 6 GB slot, after the desktop cook and isolated binding preparation.
set -eu
cd "$(dirname "$0")/.."
export TMPDIR="$PWD/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
repo=$(cd ../../.. && pwd)
arena="$PWD/review/arena_mm7"
python3 scripts/18_game_lods.py
"$repo/tools/run_game.sh" --isolated arena-lods-m352 --world mm7 --map 7d05.blv --assets "$PWD/work/runtime_root" --warmup 1 --seconds 180 \
  --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set video.shadows=true \
  --set "debug.ai_arena_path=$arena/arena.yml" --set "debug.screenshot_tour_path=$arena/forced_lods.yml" >"$arena/forced.log" 2>&1
run=$(sed -n 's/^Isolated run: //p' "$arena/forced.log")
cp "$run/run.json" "$arena/forced_run.json"
rg -i 'screenshot|render lod|actor model load failed' "$run/game.log" >"$arena/forced_game.log"
python3 scripts/18_game_lods.py --sheets
