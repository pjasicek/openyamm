#!/usr/bin/env bash
# shots_c.sh: textured review pictures of the finishing round -> review/stopC
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; G=$P/work/lod0.glb; O=$P/review/stopC; T="bash $P/scripts/tv.sh"; mkdir -p $O; export LOD=
$T 640 $G $O/1_blow_from_victim.png a Attack:11:0:6:0,-.2,1.2:1.15 Attack:13:0:6:.05,-.25,1.2:1.15 Attack:14:0:6:.05,-.25,1.2:1.15 Attack:15:0:6:.05,-.25,1.2:1.15
$T 640 $G $O/1_blow_from_side.png a Attack:11:-90:6:0,-.35,1.1:1.5 Attack:13:-90:6:0,-.35,1.1:1.5 Attack:14:-90:6:0,-.35,1.1:1.5 Attack:15:-90:6:0,-.35,1.1:1.5
NOSHADOW=1 $T 700 $G $O/3_faces.png abc Standing:0:0:0:0,-.05,1.47:.36 Standing:0:55:0:0,-.03,1.47:.36 Standing:0:-90:0:0,-.05,1.47:.36
s=(); for f in 12 15 17 19 21 23 25 27; do s+=("Death:$f:-60:4:.2,-.45,.55:1.9"); done; $T 480 $G $P/work/tmp/d1.png a "${s[@]}"
s=(); for f in 28 29 30 31 32 33 35 45; do s+=("Death:$f:-60:4:.45,-.75,.55:1.9"); done; $T 480 $G $P/work/tmp/d2.png a "${s[@]}"
$P/py stack.py $O/2_death_from_side.png $P/work/tmp/d1.png $P/work/tmp/d2.png; echo SHOTSC
