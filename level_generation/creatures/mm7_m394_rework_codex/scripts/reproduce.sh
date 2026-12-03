#!/usr/bin/env bash
# Each phase takes one of the shared heavy slots and runs all jobs serially inside the indicated memory cap.
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
slot="$repo/output/xeen_model_remake/heavyslot.sh"
logs="$p/review/logs"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENYAMM_START_MINIMIZED=1
case ${1:-} in
  build)
    python3 "$p/scripts/native.py"
    python3 "$p/scripts/fit.py" > "$logs/fit.log" 2>&1
    python3 "$p/scripts/stage.py" > "$logs/cook.log" 2>&1
    python3 "$p/scripts/viewer.py"
    ;;
  capture)
    bash "$p/scripts/browser.sh" > "$logs/browser.log" 2>&1
    mkdir -p "$p/work/diver"
    (cd "$p/work/diver" && "$repo/build/game/openyamm" --asset-root "$p/work/stage/roots/after" \
      --world mm7 --headless-run-scenario "$p/scripts/diver.yml") > "$logs/diver.log" 2>&1
    shift
    for side in "$@"; do
        for mode in poses pursuit; do
            python3 "$p/scripts/game.py" "$side" "$mode" > "$logs/game-$side-$mode.log" 2>&1
        done
    done
    for quality in 1 3; do
        python3 "$p/scripts/distances.py" "$quality" > "$logs/switches-$quality.log" 2>&1
    done
    python3 "$p/scripts/media.py" > "$logs/media.log" 2>&1
    bash "$p/scripts/regression.sh" > "$logs/regression.log" 2>&1
    ;;
  measure)
    shift
    bash "$p/scripts/gates.sh" "$@" > "$logs/gates.log" 2>&1
    python3 "$p/scripts/lods.py" > "$logs/lods.log" 2>&1
    python3 "$p/scripts/winding.py" > "$logs/winding-all.txt" 2>&1
    ;;
  blender)
    bash "$p/scripts/editable.sh" > "$logs/editable.txt" 2>&1
    bash "$p/scripts/switches.sh" > "$logs/switch-render.log" 2>&1
    ;;
  *)
    sides=(before after)
    if [[ ${1:-} == --candidate-only ]]; then sides=(after); fi
    "$slot" 4 bash "$0" build
    "$slot" 6 bash "$0" capture "${sides[@]}"
    "$slot" 4 bash "$0" measure "${sides[@]}"
    "$slot" 16 bash "$0" blender
    ;;
esac
