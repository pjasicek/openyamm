#!/usr/bin/env bash
# run_b.sh <tag>: assemble the far levels, films, sheets, see-through -> work/reduce/{mm8_m604.glb, L1..L3.jpg}
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; PY="../claude_shared/gltf_venv/bin/python -B -W ignore"; export OMP_NUM_THREADS=3
$PY scripts/reduce/assemble.py work/before_reduce/mm8_m604.glb work/reduce/mm8_m604.glb work/reduce/maps 1,2,3 work/reduce/sh; $PY scripts/reduce/sword_assemble.py work/before_reduce/mm8_m604_sword_opus.glb work/reduce/mm8_m604_sword_opus.glb work/reduce/maps
for l in 0 1 2 3; do $PY scripts/reduce/holes.py $l work/reduce/mm8_m604.glb > work/reduce/tmp/h$l.txt 2>&1 & done
bash scripts/reduce/film.sh $1 $P/work/reduce/mm8_m604.glb weapon=$P/work/reduce/mm8_m604_sword_opus.glb 2>&1 | tail -5 | cut -c1-300; for l in 1 2 3; do $PY scripts/reduce/lodsheet.py $1 $l work/reduce/L$l.jpg 2>&1 | tail -1 | cut -c1-600; done; wait; grep -h ppm work/reduce/tmp/h?.txt | cut -c1-120; echo DONE_B
