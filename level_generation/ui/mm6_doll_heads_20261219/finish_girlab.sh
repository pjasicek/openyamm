#!/bin/bash
# finish_girlab.sh <row> <dir> <a|b>: after the redraws of build_girlab_r2.sh: skin hue, stray pixels, outlines, elbow
ROW=$1; OUT=$2; L=$3; PY=${PY:-python}
if [ "$L" = b ]; then
  "$PY" skin_tone.py 41 $OUT --reference 232,206,248,232 --per-pixel --strength 0.75 --feather 2 \
    --box bod:232,254,300,300 lho:225,292,300,440 lhu:250,292,310,420 lhd:250,292,310,430 rhd:40,250,150,400 \
    rhu:84,282,150,314 rhb:84,282,124,314 > /dev/null
  "$PY" repair_colour.py $ROW $OUT --box 130,262,142,284 --bad skin
fi
for key in rhu rhb; do
  "$PY" repair_colour.py $ROW $OUT --key $key --box 94,282,146,289 --bad dim
  "$PY" restore_box.py $ROW $OUT --key $key --box 122,282,150,318
done
"$PY" repair_colour.py $ROW $OUT --box 200,574,212,606 --bad grey
[ "$L" = a ] && "$PY" repair_colour.py $ROW $OUT --box 218,608,232,632 --bad grey
[ "$L" = a ] && "$PY" repair_colour.py $ROW $OUT --box 228,440,242,472 --bad red
[ "$L" = b ] && "$PY" repair_colour.py $ROW $OUT --box 240,390,248,398 --bad grey
round() { "$PY" round_region.py $ROW $OUT $OUT.r --region $1 --sigma $2 --level $3 --ease 2 > /dev/null; rm -rf $OUT; mv $OUT.r $OUT; }
round 84,282,124,294 4 160
round 84,300,112,314 3 150
"$PY" conform.py smooth $ROW $OUT $OUT.r > /dev/null && rm -rf $OUT && mv $OUT.r $OUT
"$PY" elbow_seam.py $ROW $OUT > /dev/null
# the separate smoothing opened steps at the elbow: the arm as one outline again
bash curve_girl$L.sh $OUT
"$PY" elbow_seam.py $ROW $OUT > /dev/null
[ "$L" = a ] && "$PY" repair_colour.py $ROW $OUT --box 143,278,149,294 --bad skin
[ "$L" = a ] && "$PY" repair_colour.py $ROW $OUT --box 234,326,250,383 --bad notred
"$PY" leg_outline.py $ROW $OUT --box 205,300,264,480 --sigma 6 --level 140 --keep 248,290,264,316 > /dev/null
"$PY" leg_outline.py $ROW $OUT --box 100,400,264,530 --sigma 4 --level 140 > /dev/null
"$PY" leg_outline.py $ROW $OUT --box 100,330,172,430 --sigma 5 --level 140 > /dev/null
"$PY" leg_outline.py $ROW $OUT --box 100,490,150,566 --sigma 6 --level 150 > /dev/null
"$PY" side_curve.py $ROW $OUT --side left --points "298:143.2 304:143.8 310:144.5 316:145.2 322:145.8 330:146.2 345:146.6" > /dev/null
[ "$L" = a ] && "$PY" side_curve.py $ROW $OUT --side left --points "234:134.6 238:133.2 242:132.1 246:131.1 250:130.1 254:129.2 258:128.8 261:129.2 264:130.5 267:132.7 270:135.5 273:138.8" > /dev/null
"$PY" arm_even.py $ROW $OUT
"$PY" elbow_seam.py $ROW $OUT > /dev/null
"$PY" touch_girlab.py $ROW $OUT
# the hands: fist with thumb (two-hander and second weapon share lhu; lhd is the shield's), the hanging hand
SIZE=$([ "$L" = a ] && echo 1 || echo 0.92)
for key in lhu lhd; do
  "$PY" put_hand.py $OUT/grl$L$key.png work/hands_r3/fist_grip.png --box=-14,56,50,124 --line 18,86,0,1 --scale $SIZE \
    --about 18,86 --contrast 1.4 --close 24 > /dev/null
done
"$PY" put_hand.py $OUT/grl${L}rhd.png work/hands_r3/h1.png --box=-6,54,66,122 --line 36,84,-0.8,0.6 --scale 0.97 --about 36,84 > /dev/null
[ "$L" = a ] && "$PY" repair_colour.py $ROW $OUT --box 128,262,144,277 --bad skin
true
