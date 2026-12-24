#!/usr/bin/env bash
# face_try.sh <shape json> : probe body with this shape, head beside the masters -> review/face_try.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; n=$(basename $1 .json)
LIMIT=300 bash $P/scripts/any.sh bash $P/scripts/steps.sh "body.py --probe $1" "sh:/snap/bin/blender --background --factory-startup --python $P/scripts/eye_shot.py -- $P/work/tmp/$n.blend $P/work/tmp/$n.png $P/work/tmp/${n}_body.png" | grep -v '^GRIP\|^OBJ'
grep -hE "WIDTH|THIGH" $P/work/logs/*probe*$n*.log
python3 $P/scripts/face_cmp.py $P/work/tmp/$n.png $P/review/face_try_$n.png
