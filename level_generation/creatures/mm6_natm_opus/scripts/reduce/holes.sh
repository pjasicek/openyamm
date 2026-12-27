#!/usr/bin/env bash
# holes.sh <tag>: holes.py on every level, all frames of all clips, old beside new -> work/logs/holes_<tag>_L<n>.txt
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; mkdir -p $P/work/reduce/tmp; export TMPDIR=$P/work/reduce/tmp; for l in ${L:-3 2 1}; do bash $P/../opus_wave/heavy3.sh 6 env OMP_NUM_THREADS=8 $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/reduce/holes.py $l $P/work/before_reduce/mm6_natm.glb $P/work/reduce/$1.glb > $P/work/logs/holes_$1_L$l.txt 2>&1; echo "L$l exit $?"; done
