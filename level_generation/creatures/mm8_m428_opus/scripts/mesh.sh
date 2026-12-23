#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# high -> low -> rig, with clay pictures of the game mesh.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}
$S/bl.sh high.py || exit 1
$S/bl.sh low.py || exit 1
$S/bl.sh rig_mesh.py || exit 1
$S/bl.sh shot.py $P/work/low.blend $P/review/low.png views=front,left,back,tq res=1000 at=0,0,.9 size=1.95 &
$S/bl.sh shot.py $P/work/low.blend $P/review/low_torso.png views=front,tqr,left,back res=900 at=0,0,1.27 size=.95 &
$S/bl.sh shot.py $P/work/low.blend $P/review/low_head.png views=front,tqr,left,back res=900 at=0,-.02,1.63 size=.38 &
wait
