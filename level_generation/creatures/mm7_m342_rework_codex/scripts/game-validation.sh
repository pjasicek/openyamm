#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
project="$PWD"
repo=$(cd ../../.. && pwd)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 TMPDIR="$project/work/tmp"
python3 "$repo/tools/xeen/build_world.py" --check > review/gates/xeen-world.log 2>&1
"$repo/tools/run_game.sh" --isolated validation-m342-female --prepare-only --world mm7 --map 7d05.blv --assets "$project/work/runtime_root" --binary "$project/scripts/game-entry.sh" > review/gates/validation.log 2>&1
