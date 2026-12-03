#!/usr/bin/env bash
set -eu
proj=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$proj/../../.." && pwd)
export TMPDIR="$proj/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$proj"
python3 "$repo/tools/xeen/build_world.py" --check > review/gates/13_xeen_world.log 2>&1
"$repo/tools/run_game.sh" --isolated candidate-m352-validation --prepare-only --world mm7 --map 7d05.blv --assets "$proj/work/runtime_root" --binary "$proj/scripts/13_regression_entry.sh" > review/gates/13_isolated_regression.log 2>&1
