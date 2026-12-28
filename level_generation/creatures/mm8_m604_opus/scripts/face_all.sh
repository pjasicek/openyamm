#!/usr/bin/env bash
# face_all.sh: the accepted head into LOD0 (face_in.py, glb.sh -> export/, work/before_reduce), then the shapes of the far levels and the shadows
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=3; PY="../claude_shared/gltf_venv/bin/python -B -W ignore"; T=$P/work/reduce/tmp
$PY scripts/face_in.py > work/logs/face_in.txt 2>&1; tail -1 work/logs/face_in.txt; bash scripts/glb.sh | head -1; cp --remove-destination export/mm8_m604.glb work/before_reduce/mm8_m604.glb
for l in 1 2; do $PY scripts/reduce/shape.py $l - work/reduce/s$l.npz > $T/s$l.txt 2>&1 & done; $PY scripts/reduce/shape.py 3 - work/reduce/s3.npz > $T/s3.txt 2>&1 & $PY scripts/reduce/shadow.py work/reduce/sh > $T/sh.txt 2>&1 & wait; echo SHAPES
