#!/usr/bin/env bash
# Weak-texel picture (red: no painting saw it well) -> review/stopB/9_weak_texels.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus
$P/py weak.py; $P/py export.py $P/work/tmp/weak.glb maps_weak | tail -1
B=0,0,.83:1.75; T=Standing:0; bash $P/scripts/v.sh $P/work/tmp/weak.glb $P/review/stopB/9_weak_texels.png a $T:0/3:$B $T:90/3:$B $T:180/3:$B $T:270/3:$B $T:0/0:@B_Head+0,-.03,.05:.27 $T:-38/2:@B_Head+0,-.03,.05:.27 $T:180/8:0,0,1.40:.35 $T:0/-35:@B_Head+0,-.05,0:.25 res=640 cols=4 flat=1 raw=1
