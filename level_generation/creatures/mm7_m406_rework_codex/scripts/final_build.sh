#!/usr/bin/env bash
set -eu
p=level_generation/creatures/mm7_m406_rework_codex
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$p/scripts/garment.py"
python3 "$p/scripts/finish.py"
python3 "$p/scripts/clearances.py" > "$p/review/gates/clearances.log"
python3 "$p/scripts/jerk.py" > "$p/review/gates/jerk.log"
bash "$p/scripts/lods.sh" > "$p/work/lods.log" 2>&1
bash "$p/scripts/gates.sh"
python3 "$p/scripts/stage.py" > "$p/work/stage.log" 2>&1
