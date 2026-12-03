#!/bin/bash
set -eu
p="$PWD"; repo=$(cd ../../.. && pwd); bin="$repo/build/game/openyamm"
export OPENYAMM_START_MINIMIZED=1
for w in mm6 xeen; do
  if [[ $w == mm6 ]]; then opts=(--map oute3.odm --position -9728 -11319 161 --yaw-radians 1.570796327); else opts=(--map xeen_x1.odm --position -5888 7900 640 --yaw-radians 4.71238898); fi
  for v in after before; do
    out="$p/review/game/${w}_${v}"; log="$p/review/logs/game_${w}_${v}.log"
    "$repo/tools/run_game.sh" --isolated "a15-$w-$v" --binary "$bin" --assets "$p/work/roots/$v" --world "$w" "${opts[@]}" --pitch-degrees 4 \
      --set video.resolution=1600x900 --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set "debug.menu_input_tour_path=$out/tour.yml" --warmup 0 --seconds 12 > "$log" 2>&1
    run=$(sed -n 's/^Isolated run: //p' "$log")
    test -s "$out/tiers.png"
    cp "$run/run.json" "$out/run.json"
    if rg 'Actor model load failed' "$run/game.log"; then exit 1; fi
  done
done
