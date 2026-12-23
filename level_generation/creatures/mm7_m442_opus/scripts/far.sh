#!/usr/bin/env bash
# far.sh [maps]: far geometry, far UVs, build (with "maps" the LOD0 maps are composed again), pictures of LOD2 and LOD3 in work/tmp/l2.png, l3.png
P=$(realpath "$(dirname "$0")/.."); T=$P/work/tmp; [[ -n ${SKIP:-} ]] || $P/scripts/b.sh "far_geo.py 2 3" | grep -E "FAR|TWINS|rror"; CAP=6 LIMIT=1200 $P/scripts/b.sh "far_uv.py 2" "far_uv.py 3" | grep -E "UV far|->"
n=nomaps; [[ ${1:-} == maps ]] && n=; bash $P/scripts/build.sh $n > $P/work/logs/build.log 2>&1; tail -3 $P/work/logs/build.log | cut -c1-200
CAP=4 $P/scripts/b.sh "view.py $T/l2.png Standing:0 ab 2 0/3/B_Spine1/.75;-90/10/B_Spine1/.75;180/3/B_Spine1/.75;0/5/.45/.7;-30/2/B_Head/.42;150/2/B_Head/.42 560 emit" "view.py $T/l3.png Standing:0 ab 3 0/3/B_Spine1/.75;-90/10/B_Spine1/.75;180/3/B_Spine1/.75;0/5/.45/.7;-30/2/B_Head/.42;150/2/B_Head/.42 560 emit" | grep -c VIEW
