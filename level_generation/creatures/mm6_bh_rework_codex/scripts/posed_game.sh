#!/bin/bash
set -eu
p="$PWD"; repo=$(cd ../../.. && pwd); bin="$repo/build/game/openyamm"
export OPENYAMM_START_MINIMIZED=1
python3 scripts/posed_game.py
for w in mm6 xeen; do
  for v in after before; do
    out="$p/review/game/${w}_${v}"; log="$p/review/logs/posed_${w}_${v}.log"
    map=oute3.odm; if [[ $w == xeen ]]; then map=xeen_x1.odm; fi
    "$repo/tools/run_game.sh" --isolated "a15-display-$w-$v" --binary "$bin" --assets "$p/work/roots/$v" --world "$w" --map "$map" --warmup 0 --seconds 12 --set debug.time_scale=0.05 --set video.resolution=1600x900 --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set "debug.ai_arena_path=$out/display.arena.yml" --set "debug.screenshot_tour_path=$out/posed.yml" > "$log" 2>&1
    run=$(sed -n 's/^Isolated run: //p' "$log")
    test -s "$out/01-tiers.png"
    cp "$run/run.json" "$out/posed_run.json"
    if rg 'Actor model load failed' "$run/game.log"; then exit 1; fi
  done
done
