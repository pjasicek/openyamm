#!/bin/bash
set -eu
p="$PWD"; repo=$(cd ../../.. && pwd); root="$p/work/roots/after"; bin="$repo/build/game/openyamm"
python3 scripts/death_probe.py
for w in mm6 xeen; do
  out="$p/review/game/$w/death"; map=oute3.odm; if [[ $w == xeen ]]; then map=xeen_x1.odm; fi
  (cd "$p/work/checks"; "$bin" --asset-root "$root" --world "$w" --headless-run-scenario "$out/death.yml" --scenario-no-color) > "$p/review/logs/death_$w.log" 2>&1 || failed=1
  "$repo/tools/run_game.sh" --isolated "a15-death-$w" --binary "$bin" --assets "$root" --world "$w" --map "$map" --warmup 0 --seconds 20 --set video.resolution=1280x720 --set debug.actor_models=true --set debug.time_scale=0.32 --set "debug.menu_input_tour_path=$out/tour.yml" > "$p/review/logs/desktop_death_$w.log" 2>&1
  run=$(sed -n 's/^Isolated run: //p' "$p/review/logs/desktop_death_$w.log"); cp "$run/run.json" "$run/ai_trace.log" "$out/"
done
exit "${failed:-0}"
