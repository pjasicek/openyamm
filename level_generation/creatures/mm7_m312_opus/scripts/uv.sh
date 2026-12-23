#!/usr/bin/env bash
# uv.sh : both unwraps side by side (frozen mesh)
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus; export TMPDIR=$D/work/tmp
b() { /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python $D/scripts/uv.py -- $1 $2 > $D/work/logs/uv_$1.log 2>&1; echo "$1 $?"; }
b Head $1 & b Body $1 & wait; grep -h "^UV\|^GEO\|allback\|lining" $D/work/logs/uv_*.log
