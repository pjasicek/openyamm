#!/bin/bash
set -eu
p="$PWD"; repo=$(cd ../../.. && pwd); bin="$repo/build/game/openyamm"
for label in xeen_cast_fixture xeen mm6; do
  w=${label%%_*}; out="$p/review/game/$label/release"; mkdir -p "$out"
  root="$p/work/roots/after"; map=xeen_x1.odm
  if [[ $label == xeen_cast_fixture ]]; then root="$p/work/roots/$label"; fi
  if [[ $w == mm6 ]]; then map=oute3.odm; fi
  "$repo/tools/run_game.sh" --isolated "a15-timed-$label" --binary "$bin" --assets "$root" --world "$w" --map "$map" --warmup 0 --seconds 13 --set video.resolution=1280x720 --set debug.actor_models=true --set debug.time_scale=0.45 --set "debug.ai_arena_path=$p/review/game/$label/combat.arena.yml" --set "debug.screenshot_path=$out/frame.png" --set debug.screenshot_delay_seconds=0.05 --set debug.screenshot_burst_count=26 --set debug.screenshot_burst_interval_ms=160 > "$p/review/logs/timed_$label.log" 2>&1
  run=$(sed -n 's/^Isolated run: //p' "$p/review/logs/timed_$label.log")
  cp "$run/run.json" "$run/ai_trace.log" "$out/"
  rg 'Screenshot:.*trace t=' "$run/game.log" > "$out/frames.log"
done
