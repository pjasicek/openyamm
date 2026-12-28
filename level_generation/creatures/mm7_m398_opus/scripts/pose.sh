#!/bin/bash
# pose.sh <out name> <pose specs>: clips.py for Standing, export, comparison with the bitmaps
S=$(dirname "$0"); P=$S/..; bash $S/g.sh clips.py ${CLIPS:-Standing} -- export.py x $P/work/export/mm7_m398.glb | grep -vE "tris|channels"; bash $S/bl.sh pose_cmp.py review/inputs/$1.png $2 ${3:-2}
