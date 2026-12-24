#!/usr/bin/env bash
# Boards for STOP B in review/stopB/ from the final GLB, three renders at a time: stopb_boards.sh [glb]. farboards.sh makes the preview textures of the far maps first.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; G=${1:-$P/export/mm8_m416.glb}; O=$P/review/stopB; V="bash $P/scripts/v.sh $G"; T=Standing:0; H=@B_Head+0,-.03,.07:.32; B=0,0,.95:1.95; mkdir -p $O
j=$P/work/tmp/boards_jobs.txt; : > $j
for t in a b c; do echo "$V $O/2_face_$t.png $t $T:0/0:$H $T:-38/2:$H $T:80/0:$H $T:0/3:$B res=800 cols=4 bare=1" >> $j; done
echo "$V $O/1_turnaround.png a $T:0/3:$B $T:45/3:$B $T:90/3:$B $T:180/3:$B $T:270/3:$B $T:315/3:$B res=900 cols=3" >> $j
echo "$V $O/3_cloth.png a $T:0/3:0,-.1,1.28:.5 $T:180/8:0,0,1.35:.6 $T:-80/5:@B_Pelvis+0,0,-.12:.6 $T:25/10:0,0,.22:.6 res=1000 cols=2" >> $j
echo "$V $O/4_hands.png a $T:-60/3:@B_R_Hand:.30 $T:20/3:@B_R_Hand:.30 $T:-140/3:@B_R_Hand:.30 $T:75/3:@B_L_Hand:.30 $T:160/3:@B_L_Hand:.30 Attack:13:60/5:@B_L_Hand:.34 res=850 cols=3" >> $j
s=; for az in 0 -80; do for f in 0 4 7 10 13 15 17 21 28; do s+=" Attack:$f:$az/4:0,-.1,.95:2.0"; done; done
echo "$V $O/5_attack.png a $s res=420 cols=9" >> $j
for l in 0 1 2 3; do echo "$V $O/6_lod$l.png a $T:0/0:$H $T:-38/2:$H $T:80/2:$H $T:0/3:0,-.1,1.25:.65 $T:-80/5:@B_Pelvis+0,0,-.12:.6 $T:0/3:$B $T:145/3:$B Attack:13:-60/5:$B res=600 cols=4 lod=$l" >> $j; done
for l in 2 3; do echo "$V $O/6b_face_lod$l.png a $T:0/0:@B_Head+0,-.03,.03:.17 $T:-38/2:@B_Head+0,-.03,.03:.17 $T:38/2:@B_Head+0,-.03,.03:.17 res=800 cols=3 lod=$l bare=1 flat=1" >> $j; done
echo "$V $O/9_right_hand_close.png a $T:20/3:@B_R_Hand:.2 $T:-60/3:@B_R_Hand:.2 $T:-20/-15:@B_R_Hand:.2 res=900 cols=3" >> $j
xargs -P 4 -I{} bash -c '{} 2>&1 | tail -1' < $j
(cd $P; T=3 ./py boards.py traj > /dev/null 2>&1; cp review/stopA2/5_trajectories.png $O/5b_trajectories.png)
