#!/usr/bin/env bash
# far_paint.sh: only the final textures of LOD1 to LOD3 of the body again (after dark_paint.py); shapes, charts and the staff stay. About 10 minutes. Start: LOCAL=1 ../opus_wave/wave_heavy.sh g 16 bash scripts/far_paint.sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; L=$P/work/logs; export OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=5; unset DRAFT
b() { python3 -W ignore -B $P/scripts/far_bake.py $1 > $L/bk_$1.txt 2>&1 || echo "bake $1 FAILED"; }
b 1 & b 3 & wait; b 2; tail -qn 1 $L/bk_1.txt $L/bk_2.txt $L/bk_3.txt; echo "PAINT fin $(date +%T)"
