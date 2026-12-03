#!/usr/bin/env bash
set -eu
p=level_generation/creatures/mm7_m406_rework_codex
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$PWD/$p/work/tmp"
h=output/xeen_model_remake/heavyslot.sh
"$h" 4 python3 "$p/scripts/stage.py" > "$p/work/stage.log" 2>&1
"$h" 6 python3 "$p/scripts/game.py" candidate out
"$h" 6 bash "$p/scripts/regression.sh"
