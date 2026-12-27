#!/bin/bash
# STOP A strips on the game mesh: strips.sh -> review/stopa/strip_*.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; S=$P/scripts; PY=$P/../claude_shared/gltf_venv/bin/python; O=$P/review/stopa; export OMP_NUM_THREADS=2
f() { $PY $S/film.py "$@" 2>&1 | tail -1; }
f Attack 0,4,8,11,12,13,14,15,16,17,18,19,20,22,26,34,42 front,left h=380 wide=3.0 z=1.15 out=attack &
f Walking 0-29/3 front,left h=360 wide=2.3 z=1.05 out=walk &
f Running 0-20/2 front,left h=360 wide=2.3 z=1.05 out=run &
wait
f Sprint 0-16/2 front,left h=360 wide=2.3 z=1.05 out=sprint &
f Death 0,5,9,13,15,17,20,25,30,35,40,45,60 left,front h=360 wide=2.8 z=.8 out=death &
f Cast 0,4,8,11,14,17,20,25,31,37,43 front,left h=360 wide=2.4 z=1.05 out=cast &
wait
f Hit 0,2,4,6,8,10,13,16,20 front,left h=360 wide=2.4 z=1.05 out=hit &
f Fidget 0,8,16,24,32,40,48,56,64,72 front,left h=360 wide=2.6 z=1.05 out=fidget &
wait
for n in attack walk run sprint death cast hit fidget; do cp $P/work/film/$n.png $O/strip_$n.png; done
