#!/bin/bash
# all bakes on the frozen UVs: bakes.sh [set ...]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; T=$P/scripts/paint; export TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1; [ $# -gt 0 ] || set -- Body Head Bow
one() { /snap/bin/blender --background --factory-startup -t 3 --python-exit-code 1 --python $T/bake.py -- $1 $2 > $P/work/uv2/bake_$1_${2%/*}.txt 2>&1; grep -E "BAKED|Error" $P/work/uv2/bake_$1_${2%/*}.txt; }
for s in "$@"; do case $s in Body) n=3;; Head) n=2;; *) n=1;; esac; for ((i=0;i<n;i++)); do one $s $i/$n & done; done; wait
for s in "$@"; do case $s in Body) n=3;; Head) n=2;; *) n=1;; esac; python3 $T/bake_join.py $s $n; done
