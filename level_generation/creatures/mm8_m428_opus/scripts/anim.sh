#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# clips (side by side), real-mesh gates and whole-body strips: [ROWS=bf,bs] [CELL=300] anim.sh [clip ...]
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; C=${P%/*}; PY=$C/claude_shared/gltf_venv/bin/python
L=${@:-Standing Walk2 Running Attack Hit Fidget Death}; mkdir -p $P/work/parts; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for c in $L; do PART=$P/work/parts/$c.npz $PY -W ignore $S/clips.py $c > $P/work/logs/clip_$c 2>&1 & done; wait
for c in $L; do grep -v "hip\|death roll" $P/work/logs/clip_$c | cut -c1-430; done; $PY $S/merge.py $L || exit 1
for c in $L; do n=12; [ $c = Standing ] && n=3; [ $c = Attack ] && n=16; TAIL=80 LIMIT=560 THREADS=2 $S/bl.sh gate.py $c > $P/work/logs/gate_$c 2>&1 & $S/bl.sh strip.py $P/review/s_$c.png $c $n rows=${ROWS:-bf,bs} cell=${CELL:-300} > /dev/null & done; wait
for c in $L; do cat $P/work/logs/gate_$c; done
