#!/usr/bin/env bash
# face_sheet.sh [blend] [out]: a head at full size (front, his left and right three-quarter, profile, from below) beside the masters, with eye and mouth close-ups -> review/face_sheet.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; B=${1:-$P/work/low.blend}; T=$P/work/tmp
bash $P/scripts/steps.sh "shots.py $B $T/fs_a.png views=front,tq,tqr,right,low size=.29 at=0,-.045,1.590 res=900 + $B $T/fs_eye.png views=front size=.100 at=0,-.12,1.595 res=900 + $B $T/fs_mouth.png views=front,tq size=.080 at=0,-.14,1.533 res=900"
$P/../claude_shared/gltf_venv/bin/python $P/scripts/face_sheet.py ${2:-$P/review/face_sheet.png}
