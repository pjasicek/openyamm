#!/usr/bin/env bash
# allframes.sh <glb> <name>: every frame of Walk, Run, Attack, Death from side and front -> work/tmp/<name>_<clip>_<k>.png, two renders at a time
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; G=$1; N=$2
job() { c=$1; k=$2; a=$3; b=$4; s=(); for f in $(seq $a $b); do s+=("$c:$f:-90:3:$5" "$c:$f:0:3:$5"); done; bash $P/scripts/tv.sh 260 $G $P/work/tmp/${N}_${c}_$k.png a "${s[@]}"; }
( job Walk 0 0 18 0,-.05,.88:2.1; job Walk 1 19 36 0,-.05,.88:2.1; job Run 0 0 13 0,-.05,.92:2.1; job Run 1 14 27 0,-.05,.92:2.1 ) &
( job Attack 0 0 20 0,-.1,1.0:2.3; job Attack 1 21 40 0,-.1,1.0:2.3; job Death 0 0 20 0,.2,.75:2.4; job Death 1 21 42 0,.3,.6:2.4 ) &
wait
