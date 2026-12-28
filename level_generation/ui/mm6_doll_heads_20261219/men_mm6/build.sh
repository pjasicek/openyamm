#!/bin/bash
# Layers of one man from his final paintings: bash men_mm6/build.sh <letter> [out dir]
# T=<dir>: the template layers (men_mm6/own_outline.py), default MMerge's own.
# Needs final/qwen_pose{A,B,C}.png (men_mm6/own_outline.py). Cut into the MMerge layers' shapes, lhd's forearm
# from lhu, then the joins: underlap, holes, elbow seam, soft outline; check_doll at the end.
cd "$(dirname "$0")/.."
declare -A ROW=([a]=38 [b]=40 [c]=42 [h]=44 [d]=46 [e]=47 [f]=48 [g]=49)
m=$1; r=${ROW[$m]}; W=work/men_mm6/male$m; L=${2:-$W/layers}
cp $W/poses/poses.json $W/final/poses.json
python poses.py cut $r ${T:-$W/mmerge} $W/final $L --head-rows 0 --beside-arm ${BESIDE:-0} --skin-seams | tail -1
python men_mm6/vest_edge.py $m $L
python men_mm6/lhd_from_lhu.py $r $L
bod=$(python -c "import poses; print(poses.assets($r)['bod'])")
python underlap.py $r $L $L/$bod.png | tail -1
python fill_holes.py $L --row $r | tail -1
python elbow_seam.py $r $L | tail -1
python soft_edge.py $r $L | tail -1
python men_mm6/sword_arm.py $m $L
python men_mm6/vest_edge.py $m $L --again
python underlap.py $r $L $L/$bod.png | tail -1  # the soft outline reopens pixels the arms hide (maleh's elbow)
python men_mm6/elbow_stub.py $m $L
if [ $m = e ]; then  # Qwen painted malee's sword bracer plain: it takes the hanging arm's
  python men_mm6/sword_bracer.py $L/maleelhu.png $L/maleerhu.png $L/maleerhu.png
fi
python check_doll.py $r $L --sheet $W/check_$m.png $CHECK
