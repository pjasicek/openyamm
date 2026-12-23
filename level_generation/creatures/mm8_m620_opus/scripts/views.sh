#!/usr/bin/env bash
# The standard textured review: views.sh <glb> <tag> [tier a|b|c] -> review/<tag>_{body,head,close}.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus; G=$(realpath "$1"); V=$P/review; T=${3:-a}; v() { bash $P/scripts/r.sh 4 view.py "$@" 2>&1 | grep -E "Error|line" ; }
v $G $V/$2_body.png $T Standing:0:0/3:0,0,.9:1.95 Standing:0:40/3:0,0,.9:1.95 Standing:0:90/3:0,0,.9:1.95 Standing:0:180/3:0,0,.9:1.95 res=900 &
v $G $V/$2_head.png $T Standing:0:0/0:@B_Head+0,-.03,.05:.36 Standing:0:40/3:@B_Head+0,-.03,.05:.36 Standing:0:-70/3:@B_Head+0,-.03,.05:.36 Standing:0:175/10:@B_Head+0,-.03,.05:.36 cols=4 res=900 &
v $G $V/$2_close.png $T Standing:0:0/3:0,-.1,1.3:.60 Standing:0:-60/0:@B_R_Hand:.32 Standing:0:-150/0:@B_R_Hand:.32 Standing:0:60/0:@B_L_Hand:.32 Attack:27:-60/5:@B_R_Hand:.34 Attack:27:20/10:@B_R_Hand:.34 Standing:0:0/3:0,0,.6:.7 Standing:0:-40/8:0,0,.2:.6 res=720 & wait
