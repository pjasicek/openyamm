#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
# Face variants side by side: face_try.sh a b c. Each reads work/var/<n>.json (changes on top of scripts/face_targets.json), builds body and head in its own copy, renders the bare face beside the master.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; J=()
for n in "$@"; do d=$P/work/var/$n; mkdir -p $d/scripts $d/work/tmp; cp $P/scripts/*.py $P/scripts/pose.json $d/scripts/; [[ -f $P/work/var/$n.sculpt.json ]] && cp $P/work/var/$n.sculpt.json $d/scripts/face_sculpt.json; python3 $P/scripts/face_merge.py $P/scripts/face_targets.json $P/work/var/$n.json $d/scripts/face_targets.json || exit 1
  J+=("../work/var/$n/scripts/seq.py body.py + head.py + heads.py $d/work/head.blend $d/face.png views=0/0,35/5,90/0 at=0,-.03,1.452 size=.27 res=900 src=$d/work/head.blend + shot.py $d/work/head.blend $d/hair.png views=front,tqr,right,back at=0,.03,1.49 size=.46 res=900"); done
TAIL=4 $P/scripts/b.sh "${J[@]}"; python3 $P/scripts/face_sheet.py "$@"
