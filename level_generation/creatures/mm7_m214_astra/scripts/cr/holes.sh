#!/bin/bash
# see_through.py with the material in the list, clips side by side: holes.sh (through lane_e.sh server 6)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra
G=$P/review/stop_a/mm7_m214_astra.glb; O=$P/work/cr/gates; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=1; mkdir -p $O
r() { n=$1; shift; /snap/bin/blender --background --factory-startup --threads 1 --python $P/scripts/cr/holes.py -- $G $O/h_$n.csv "$@" > $O/h_$n.txt 2>&1; }
r a Standing Walking Running & r b Attack & r c Hit Fidget & r d Death Dead & wait
grep -h SEE $O/h_a.txt $O/h_b.txt $O/h_c.txt $O/h_d.txt | cut -c1-330
