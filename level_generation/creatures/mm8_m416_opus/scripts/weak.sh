#!/usr/bin/env bash
# Weak-texel picture (red: no painting saw it well) -> review/stopB/10_weak_texels.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus
$P/py weak.py; $P/py export.py $P/work/tmp/weak.glb maps_weak | tail -1
B=0,0,.95:1.95; T=Standing:0; bash $P/scripts/v.sh $P/work/tmp/weak.glb $P/review/stopB/10_weak_texels.png a $T:0/3:$B $T:90/3:$B $T:180/3:$B $T:270/3:$B $T:0/0:@B_Head+0,-.03,.07:.32 $T:-38/2:@B_Head+0,-.03,.07:.32 $T:180/8:0,0,1.45:.4 $T:0/-35:@B_Head+0,-.05,0:.25 res=640 cols=4 flat=1 raw=1 bare=1
