#!/usr/bin/env bash
# tier preview textures of the far maps, then heads and figures of LOD1-3: farboards.sh [glb] [out prefix]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; G=${1:-$P/export/mm8_m416.glb}; O=${2:-$P/work/tmp/far}; T=Standing:0; H=@B_Head+0,-.03,.05:.30; B=0,0,.93:1.95; C="python3 -B $P/../claude_shared/tier_textures.py"; F=$P/work/lod/far
for l in 2 3; do $C $F/lod${l}_p0_basecolor.png $F/lod${l}_p0_mask.png $P/work/maps/ramps.json $F/tier$l 0 > /dev/null; $C $F/lod${l}_p1_basecolor.png $F/lod${l}_p1_mask.png $P/work/maps/ramps.json $F/tier${l}_head 1 > /dev/null; done
for l in 0 1 2 3; do bash $P/scripts/v.sh $G ${O}$l.png a $T:0/0:$H $T:-38/2:$H $T:80/2:$H $T:0/3:0,-.1,1.2:.7 $T:180/5:$H $T:150/3:$B $T:0/3:$B Attack:13:-60/5:$B res=560 cols=4 lod=$l & done; wait
