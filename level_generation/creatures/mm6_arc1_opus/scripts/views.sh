#!/usr/bin/env bash
# The standard textured review: views.sh <glb> <tag> [tier a|b|c] -> review/<tag>_{body,head,close}.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; G=$(realpath "$1"); V=$P/review; T=${3:-a}
bash $P/scripts/bl.sh "view.py $G $V/$2_body.png $T Standing:0:0/3:0,0,.88:1.95 Standing:0:40/3:0,0,.88:1.95 Standing:0:90/3:0,0,.88:1.95 Standing:0:180/3:0,0,.88:1.95 res=900" -- \
 "view.py $G $V/$2_head.png $T Standing:0:0/0:@B_Head+0,-.03,.05:.36 Standing:0:40/3:@B_Head+0,-.03,.05:.36 Standing:0:-70/3:@B_Head+0,-.03,.05:.36 Standing:0:175/10:@B_Head+0,-.03,.05:.36 res=900" -- \
 "view.py $G $V/$2_close.png $T Standing:0:0/3:0,-.1,1.25:.62 Standing:0:-60/0:@B_R_Hand:.30 Standing:0:0/0:@B_R_Hand:.30 Standing:0:-20/50:@B_L_Hand:.30 Attack:24:0/0:@B_L_Hand:.30 Attack:24:-60/5:@B_R_Hand:.34 Standing:0:0/3:0,0,.55:.75 Standing:0:150/8:0,0,1.2:.75 res=720"
