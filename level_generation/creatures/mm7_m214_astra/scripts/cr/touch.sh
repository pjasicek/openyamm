#!/bin/bash
# contacts of the grey GLB, clips side by side (through lane_e.sh server 8)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; O=$P/work/cr/gates; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=1
r() { /snap/bin/blender --background --factory-startup --threads 1 --python $P/scripts/cr/touch.py -- "$@" > $O/t_$1.txt 2>&1; }
r Standing Walking & r Running Hit & r Attack & r Fidget & r Death Dead & wait
for n in Standing Running Attack Fidget Death; do echo "=== $n"; grep -v "^Blender\|^$" $O/t_$n.txt; done
