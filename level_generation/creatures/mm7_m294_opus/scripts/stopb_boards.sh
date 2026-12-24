#!/usr/bin/env bash
# Boards for STOP B in review/stopB/ from the final GLB: stopb_boards.sh [glb]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; export GLB=${1:-$P/export/mm7_m294.glb}; O=$P/review/stopB; V="bash $P/scripts/vw.sh"; T=Standing:0; H=0,-.06,1.575:.33; B=0,0,.87:1.85; mkdir -p $O
bash $P/scripts/far_tiers.sh; $P/py weak.py > $P/work/logs/weak.out
$V $O/1_turnaround.png a $T:0/3:$B $T:-40/3:$B $T:-90/3:$B $T:180/3:$B $T:90/3:$B $T:40/3:$B res=900 cols=3
s=; for t in a b c; do $V $P/work/tmp/face_$t.png $t $T:0/0:$H $T:-38/2:$H $T:80/0:$H res=800 cols=3; done
python3 $P/scripts/sheet.py $O/2_faces_tiers.png 1 2400 $P/work/tmp/face_a.png $P/work/tmp/face_b.png $P/work/tmp/face_c.png
$V $O/3_hands.png a $T:75/3:@B_L_Hand+0,0,-.06:.27 $T:0/5:@B_L_Hand+0,0,-.06:.27 $T:160/3:@B_L_Hand+0,0,-.06:.27 Cast:22:-60/10:@B_R_Hand:.36 Cast:22:40/5:@B_L_Hand:.36 Cast:10:0/5:@B_L_Hand:.36 res=800 cols=3
s=; for az in 0 -90; do for f in 0 6 10 14 18 20 22 26 32 40; do s+=" Cast:$f:$az/4:0,-.1,.95:2.1"; done; done; $V $O/4_cast.png a $s res=420 cols=10
$V $O/5_cape_boots.png a $T:180/5:0,.1,.55:1.15 $T:150/-10:0,.1,.4:.95 $T:-50/8:0,-.03,.32:.75 $T:0/0:0,0,1.30:.5 res=1000 cols=4
for l in 0 1 2 3; do $V $P/work/tmp/l$l.png a $T:0/0:$H $T:-38/2:$H $T:0/3:$B $T:180/3:$B $T:180/5:0,0,1.35:.7 Hit:9:-40/5:0,0,.9:1.9 res=560 cols=6 lod=$l; done
python3 $P/scripts/sheet.py $O/6_lods.png 1 3360 $P/work/tmp/l0.png $P/work/tmp/l1.png $P/work/tmp/l2.png $P/work/tmp/l3.png
$V $O/7_weak_texels.png weak $T:0/3:$B $T:-90/3:$B $T:180/3:$B $T:90/3:$B $T:0/0:$H $T:-38/2:$H $T:80/0:$H $T:0/-25:0,-.05,1.5:.35 res=640 cols=4 flat=1
