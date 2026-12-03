#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
export TMPDIR="$p/work" OPENYAMM_START_MINIMIZED=1
for combination in mm7_before mm7_after mm8_before mm8_after; do
    world=${combination%_*}
    version=${combination#*_}
    "$repo/tools/run_game.sh" --isolated "a14-$combination" --assets "$p/work/roots/$version" --world "$world" \
      --map oute3.odm --position -9728 -11319 161 --yaw-radians 1.570796327 --pitch-degrees 4 \
      --set video.resolution=1600x900 --set debug.actor_models=true \
      --set "debug.menu_input_tour_path=$p/review/game/$combination/tour.yml" --warmup 0 --seconds 12 \
      > "$p/review/logs/game_$combination.txt" 2>&1
    run=$(sed -n 's/^Isolated run: //p' "$p/review/logs/game_$combination.txt")
    if grep -F 'Actor model load failed' "$run/game.log"; then exit 1; fi
    grep -F 'saved screenshot:' "$run/game.log"
done
mkdir -p "$p/work/regression"
cd "$p/work/regression"
run_case() {
  local world=$1 case_name=$2
  OPENYAMM_REGRESSION_FILTER="$case_name" "$repo/build/game/openyamm" --asset-root "$p/work/roots/after" \
    --world "$world" --headless-run-regression-suite actors > "$p/review/logs/$case_name.log" 2>&1
  grep -E 'PASS|FAIL' "$p/review/logs/$case_name.log" | tail -3
}
run_case mm8 mm8_wyvern_actor_models_keep_native_tiers_and_motion
run_case mm6 mm6_mm7_mm8_actor_models_build_every_binding
for world in mm7 mm8; do
  "$repo/build/game/openyamm" --asset-root "$p/work/roots/after" --world "$world" --headless-validate-actor-models \
    > "$p/review/logs/validate_$world.log" 2>&1
done

