#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# the pictures of STOP A in review/stop_a/
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; C=${P%/*}; PY=$C/claude_shared/gltf_venv/bin/python; O=$P/review/stop_a; mkdir -p $O; B=17
$S/bl.sh shot.py $P/work/low.blend $O/clay.png views=front,left,back,tq res=1000 at=0,0,.9 size=1.95 &
$S/bl.sh shot.py $P/work/low.blend $O/head_clay.png views=front,tq,left,back res=900 at=0,-.02,1.63 size=.38 &
$S/bl.sh strip.py $O/hands_clay.png Standing 1 rows=rr,rf,rs,ls,lf,lr cell=620 &
$S/bl.sh strip.py $O/attack_strip.png Attack 14 rows=bf,bs cell=330 &
$S/bl.sh strip.py $O/attack_blow.png Attack 5 f=15,19 rows=bf,br,rf,rr,lf cell=520 &
$S/bl.sh strip.py $O/attack_hands.png Attack 12 rows=rf,rr,lf,ls cell=330 &
$S/bl.sh strip.py $O/blow_pose.png Attack 1 f=$B,$B rows=bf,br cell=1000 &
wait; $PY $S/traj.py Attack $B $O/blow_pose.png $O/attack_paths.png; $PY $S/sheet.py
