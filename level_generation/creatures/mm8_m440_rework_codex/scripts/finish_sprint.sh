#!/usr/bin/env bash
set -eu
project="$PWD/level_generation/creatures/mm8_m440_rework_codex"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$project/work/tmp"
if [[ ! -f "$project/work/final-sprint-built" ]]; then
    if [[ ! -f "$project/work/before-final-sprint.glb" ]]; then
        cp "$project/export/mm8_m440.glb" "$project/work/before-final-sprint.glb"
        cp -a "$project/review/gates" "$project/work/before-final-sprint-gates"
        python3 "$project/scripts/fit.py"
    fi
    python3 "$project/scripts/sprint_channel.py"
    touch "$project/work/final-sprint-built"
fi
exec bash "$project/scripts/review.sh"
