#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TMPDIR="$p/work/tmp" OPENYAMM_START_MINIMIZED=1
for side in "$@"; do
  python3 "$p/scripts/stage.py" "$side" > "$p/review/$side/stage.log" 2>&1 || exit 1
  wd="$p/work/runs/$side"
  mkdir -p "$wd"
  cd "$wd" || exit 1
  root="$p/work/roots/$side"; game="$repo/build/game/openyamm"
  : > "$p/review/$side/runtime-status.txt"
  for world in mm8 xeen; do
    "$game" --asset-root "$root" --world "$world" --headless-validate-actor-models > "$p/review/$side/validate-$world.log" 2>&1
    echo "$world validate $?" >> "$p/review/$side/runtime-status.txt"
  done
  for filter in mm6_mm7_mm8_actor_models_build_every_binding mm8_wolf_actor_models_keep_native_sizes_and_roles; do
    world=mm8
    if [[ $filter == mm6_* ]]; then world=mm6; fi
    OPENYAMM_REGRESSION_FILTER="$filter" "$game" --asset-root "$root" --world "$world" --headless-run-regression-suite actors > "$p/review/$side/$filter.log" 2>&1
    echo "$filter $?" >> "$p/review/$side/runtime-status.txt"
  done
  for world in mm8 xeen; do
    python3 "$p/scripts/game.py" "$side" "$world"
    echo "$world capture $?" >> "$p/review/$side/runtime-status.txt"
  done
done
