#!/usr/bin/env bash
# face.sh: fit, body, comparison with the head masters (work/tmp/o_head_s.png)
D=$(dirname "$(realpath "$0")"); TAIL=60 bash "$D/bl.sh" "neutral.py" "py:facefit.py $*" "body.py" "over.py work/body.blend work/tmp/o_head.png head step=1" 2>&1 | grep "error\|after\|IOU\|rror\|head scale\|->\|lr-"; python3 "$D/small.py" "$D/../work/tmp/o_head.png" "$D/../work/tmp/o_head_s.png" 2000
