#!/usr/bin/env bash
# far.sh <levels 1 2 3 w1 w2 w3>: far levels from scripts/far.json: shape, own charts, textures (each level on its own core), numbers and sheet against the level above (work/reduce/cmp_<level>*)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm6_ske_opus; S=$P/scripts; T=$P/work/tmp; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
$C/claude_shared/partuv_venv/bin/python $S/far_geo.py "$@" || exit 1; $C/claude_shared/xatlas_venv/bin/python $S/far_uv.py "$@" || exit 1
for l in "$@"; do python3 $S/far_bake.py $l > $T/bk_$l.txt 2>&1 & done; wait; for l in "$@"; do tail -n 1 $T/bk_$l.txt; done
for l in "$@"; do [[ $l == w* ]] || python3 $S/far_cmp.py $l > $T/cmp_$l.txt 2>&1 & done; wait; for l in "$@"; do [[ $l == w* ]] || { echo "level $l"; cat $T/cmp_$l.txt; }; done
