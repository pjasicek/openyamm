#!/bin/bash
# uvs.sh [quick]: the three layouts side by side, then their figures; locks them (frozen/geo_*.npz) unless quick
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra; W=$P/work/tex; B=/snap/bin/blender; export OMP_NUM_THREADS=4
for s in Head Body Bill; do $B --background --factory-startup -P $P/scripts/claude/tex/uv.py -- $s $1 > $W/uv_$s.log 2>&1 & done; wait; grep -h "^UV\|^GEO\|FALLBACK\|Error" $W/uv_*.log
[ "$1" = quick ] || for s in Head Body Bill; do [ -e $W/frozen/geo_$s.npz ] || cp $W/geo_$s.npz $W/frozen/geo_$s.npz; done
