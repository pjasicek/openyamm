#!/usr/bin/env bash
# Boards for STOP B in review/stopB/ from the final GLB, three renders at a time: stopb_boards.sh [glb]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus; G=${1:-$P/export/mm8_m464.glb}; O=$P/review/stopB; V="bash $P/scripts/v.sh $G"; T=Standing:0; H=@B_Head+0,-.03,.05:.27; B=0,0,.83:1.75; mkdir -p $O
j=$P/work/tmp/boards_jobs.txt; : > $j
for t in a b c; do echo "$V $O/2_face_$t.png $t $T:0/0:$H $T:-38/2:$H $T:80/0:$H res=850 cols=3" >> $j; done
echo "$V $O/1_turnaround.png a $T:0/3:$B $T:45/3:$B $T:90/3:$B $T:180/3:$B $T:270/3:$B $T:315/3:$B res=900 cols=3" >> $j
echo "$V $O/3_embroidery.png a $T:0/3:0,-.1,1.28:.42 $T:180/8:0,0,1.30:.42 $T:60/8:0,0,1.38:.24 $T:80/3:.12,0,.65:.5 res=1100 cols=2" >> $j
echo "$V $O/4_hands.png a $T:75/3:@B_L_Hand:.30 $T:20/5:@B_L_Hand:.30 $T:160/3:@B_L_Hand:.30 $T:-60/3:@B_R_Hand:.30 $T:20/3:@B_R_Hand:.30 $T:-140/3:@B_R_Hand:.30 res=850 cols=3" >> $j
s=; for az in 0 90; do for f in 0 5 10 13 15 17 21 27 33; do s+=" Attack:$f:$az/4:0,-.1,.85:1.9"; done; done
echo "$V $O/5_attack.png a $s res=420 cols=9" >> $j
for l in 0 1 2 3; do echo "$V $O/6_lod$l.png a $T:0/0:$H $T:-38/2:$H $T:0/3:0,-.1,1.25:.55 $T:80/3:.1,0,.75:.55 $T:75/3:@B_L_Hand:.30 $T:-30/8:-.1,0,.25:.55 $T:0/3:$B $T:145/3:$B res=640 cols=4 lod=$l" >> $j; done
for l in 2 3; do python3 -B $P/../claude_shared/tier_textures.py $P/work/lod/far/lod${l}_p0_basecolor.png $P/work/lod/far/lod${l}_p0_mask.png $P/work/maps/ramps.json $P/work/lod/far/tier$l 0 > /dev/null; python3 -B $P/../claude_shared/tier_textures.py $P/work/lod/far/lod${l}_p1_basecolor.png $P/work/lod/far/lod${l}_p1_mask.png $P/work/maps/ramps.json $P/work/lod/far/tier${l}_head 1 > /dev/null; done      # preview textures of the far maps
xargs -P 3 -I{} bash -c '{} 2>&1 | tail -1' < $j
