#!/usr/bin/env bash
set -eu
project="$PWD/level_generation/creatures/mm8_m440_rework_codex"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$project/work/tmp"
if [[ ! -f "$project/work/contact-refined" ]]; then
    cp "$project/export/mm8_m440.glb" "$project/work/hand-heavy-far.glb"
    cp -a "$project/review/gates" "$project/work/hand-heavy-gates"
    python3 "$project/scripts/fit.py"
    bash "$project/scripts/far.sh"
    cp "$project/work/far/ogre.glb" "$project/export/mm8_m440.glb"
    touch "$project/work/contact-refined"
fi
exec bash "$project/scripts/review.sh"
