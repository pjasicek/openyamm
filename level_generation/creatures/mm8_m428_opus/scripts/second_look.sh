#!/usr/bin/env bash
# pictures for the second look at STOP A, into review/second_look/
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; C=${P%/*}; O=$P/review/second_look; mkdir -p $O; s() { $S/bl.sh shot.py "$@" > /dev/null; }
for k in low high; do
 s $P/work/$k.blend $O/head_$k.png views=front,-45/0,left,back res=900 at=0,-.02,1.630 size=.40 &
 s $P/work/$k.blend $O/sleeve_$k.png views=front,left,back res=900 at=.26,0,1.30 size=.52 &
 s $P/work/$k.blend $O/hem_$k.png views=front,left,back res=900 at=0,0,.34 size=.80 &
done; s $P/work/low.blend $O/body_low.png views=front,left,back,-45/0 res=1000 at=0,0,.9 size=1.95 &
wait; $C/claude_shared/gltf_venv/bin/python $S/second_look.py
