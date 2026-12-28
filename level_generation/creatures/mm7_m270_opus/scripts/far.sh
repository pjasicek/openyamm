#!/usr/bin/env bash
# far.sh <levels 1 2 3 w1 w2 w3>: far levels from far_spec.py: shape, own charts, textures (each level on its own core) -> work/reduce
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m270_opus; S=$P/scripts; T=$P/work/logs; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
$C/claude_shared/partuv_venv/bin/python -W ignore -B $S/far_geo.py "$@" | cut -c1-40 || exit 1; $C/claude_shared/xatlas_venv/bin/python -B $S/far_uv.py "$@" || exit 1
for l in "$@"; do python3 -W ignore -B $S/far_bake.py $l > $T/bk_$l.txt 2>&1 & done; wait; for l in "$@"; do tail -n 1 $T/bk_$l.txt; done
