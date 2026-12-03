#!/usr/bin/env bash
# Run through the heavy slot with a 6 GB cap.
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
export TMPDIR="$p/work/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cd "$p"
rel=worlds/mm7/models/mm7_m352.glb
mkdir -p work/cook_source/worlds/mm7/models
ln -sf "$p/export/mm7_m352.glb" "work/cook_source/$rel"
python3 "$repo/tools/cook_models.py" --profile desktop --source work/cook_source --output work/cooked --only "$rel" >review/gates/11_cook.log 2>&1
python3 scripts/11_review.py
arena="$p/review/arena_mm7"
"$repo/tools/run_game.sh" --isolated arena-candidate-m352 --world mm7 --map 7d05.blv --assets "$p/work/runtime_root" --warmup 1 --seconds 50 \
  --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set "debug.ai_arena_path=$arena/arena.yml" --set "debug.screenshot_tour_path=$arena/after.yml" >"$arena/after.log" 2>&1
run=$(sed -n 's/^Isolated run: //p' "$arena/after.log")
cp "$run/run.json" "$arena/after_run.json"
rg -i 'screenshot|actor model load failed|missing.*model' "$run/game.log" >"$arena/after_game.log"
[[ $(find "$arena/after" -name '*.png' | wc -l) -eq 9 ]]
