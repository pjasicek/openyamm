#!/usr/bin/env bash
# farmotion.sh: every far level in motion, from behind and both sides of the head -> review/stopB/lods_motion_<n>.png, and the blow from the victim -> 3b_from_victim.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; O=$P/review/stopB; $P/py lodview.py
bash $P/scripts/tv.sh 640 $P/work/lod0.glb $O/3b_from_victim.png b Attack:15:0:4:0,-.2,1.1:1.7 Attack:16:0:4:0,-.2,1.1:1.7 Attack:17:0:4:0,-.2,1.1:1.7 Attack:18:0:4:0,-.2,1.1:1.7 Attack:19:0:4:0,-.2,1.1:1.7
for l in 1 2 3; do LOD=$l bash $P/scripts/tv.sh 420 $P/work/tmp/level$l.glb $O/lods_motion_$l.png a Standing:0:180:0:0,0,.84:1.86 Standing:0:-90:0:0,0,1.5:.5 Standing:0:90:0:0,0,1.5:.5 Walking:5:20:0:0,0,.84:1.9 Jog:4:-60:0:0,0,.84:1.9 Attack:17:30:0:0,-.2,.95:2.1 Death:20:30:0:0,-.2,.7:2 Dead:0:140:25:0,-.2,.3:1.9; done
