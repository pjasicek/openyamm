#!/usr/bin/env bash
# film3.sh <glb> <name>: every frame of Attack and Death from the front, the left side and above -> work/tmp/<name>_<clip>_<k>.png (rows of 3 per frame), two renders at a time
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; G=$1; N=$2
job() { c=$1; k=$2; s=(); for f in $(seq $3 $4); do s+=("$c:$f:0:3:$5" "$c:$f:90:3:$5" "$c:$f:0:80:$6"); done; bash $P/scripts/tv.sh 300 $G $P/work/tmp/${N}_${c}_$k.png a "${s[@]}"; $P/../claude_shared/gltf_venv/bin/python $P/scripts/grid.py $P/work/tmp/${N}_${c}_$k.png 300 9 $P/work/tmp/${N}_${c}_${k}g.png; }
( job Attack 0 0 13 0,-.1,1.0:2.3 0,-.25,1.0:2.3; job Attack 1 14 27 0,-.1,1.0:2.3 0,-.25,1.0:2.3; job Attack 2 28 40 0,-.1,1.0:2.3 0,-.25,1.0:2.3 ) &
( job Death 0 0 13 0,.0,.95:2.4 0,.1,1.0:2.4; job Death 1 14 27 0,.3,.55:2.4 0,.35,.5:2.4; job Death 2 28 42 0,.3,.55:2.4 0,.35,.5:2.4 ) &
wait; echo FILM done
