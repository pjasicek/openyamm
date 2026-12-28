#!/bin/bash
# see.sh <glb> <tag> [LOD...]: holes per level (front faces only) with the hits per triangle -> work/tmp/see/<tag>_<mesh>.npz, <tag>_<LOD>.log; levels side by side
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; G=$1; N=$2; shift 2
for l in "${@:-LOD1}"; do env TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 /snap/bin/blender --background --factory-startup --threads 2 --python-exit-code 1 --python $P/scripts/claude/see_faces.py -- $P/work/tmp/see/$N $G $l > $P/work/tmp/see/${N}_$l.log 2>&1 & done; wait
grep -h "holes" $P/work/tmp/see/${N}_LOD*.log; echo SEEDONE
