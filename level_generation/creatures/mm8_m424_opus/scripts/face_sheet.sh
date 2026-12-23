#!/usr/bin/env bash
# face_sheet.sh: the game mesh's face at full size (front, both three-quarters, from below) beside the head masters, with eye and mouth close-ups -> review/face_sheet.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus; B=$P/work/low.blend; T=$P/work/tmp
bash $P/scripts/steps.sh "shots.py $B $T/fs_a.png views=front,tq,tqr,low size=.27 at=0,-.06,1.635 res=1000 + $B $T/fs_eye.png views=front size=.095 at=0,-.12,1.645 res=1000 + $B $T/fs_eye2.png views=tq size=.05 at=.030,-.14,1.645 res=1000 + $B $T/fs_mouth.png views=front size=.075 at=0,-.14,1.583 res=1000 + $B $T/fs_mouth2.png views=low size=.075 at=0,-.14,1.59 res=1000"
$P/../claude_shared/gltf_venv/bin/python $P/scripts/face_sheet.py
