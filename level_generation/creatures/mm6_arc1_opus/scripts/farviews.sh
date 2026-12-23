#!/usr/bin/env bash
# LOD2 and LOD3 enlarged: farviews.sh <glb> <tag> [tier] -> review/<tag>_lod2.png, _lod3.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; G=$(realpath "$1"); T=${3:-a}; j=()
for l in 2 3; do j+=("view.py $G $P/review/$2_lod$l.png $T lod=$l cols=4 res=760 Standing:0:0/3:0,0,.88:1.9 Standing:0:140/3:0,0,.88:1.9 Standing:0:0/0:@B_Head+0,-.03,.05:.40 Standing:0:-60/5:@B_Head+0,-.03,.05:.40 Attack:24:-50/5:0,-.1,1.15:1.4 Attack:24:0/0:@B_L_Hand:.35 Standing:0:-20/50:@B_L_Hand:.32 Standing:0:0/3:0,-.1,1.25:.62" --); done
bash $P/scripts/bl.sh "${j[@]:0:${#j[@]}-1}"
