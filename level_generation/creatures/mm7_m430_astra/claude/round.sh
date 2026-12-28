#!/usr/bin/env bash
# round.sh <run...>: grade, export, ready/, cook, game pictures
set -e
cd /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=8
python3 claude/paint.py compose; python3 claude/export.py; cp --remove-destination work/claude/paint.glb ready/mm7_m430.glb; cp --remove-destination work/claude/frozen/mm7_m430_dagger_astra.glb ready/; (cd ready && sha256sum actors_rows.patch mm7_m430_dagger_astra.glb mm7_m430.glb > sha256.txt); bash claude/cand.sh "$@"
