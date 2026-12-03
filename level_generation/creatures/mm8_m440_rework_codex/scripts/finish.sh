#!/usr/bin/env bash
# Full rebuild from the installed snapshot and fitted donor. Run inside heavyslot.sh 6.
set -eu
project="$PWD/level_generation/creatures/mm8_m440_rework_codex"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$project/work/tmp"
python3 "$project/scripts/fit.py"
bash "$project/scripts/far.sh"
cp "$project/work/far/ogre.glb" "$project/export/mm8_m440.glb"
touch "$project/work/baked-far"
exec bash "$project/scripts/review.sh"
