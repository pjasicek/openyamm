#!/bin/bash
# girla's and girlb's second round (2026-12-21): the arm on the right of the picture as one outline, even skin, girla's
# bodice edge, closed boots. usage: build_girlab_r2.sh a|b ; from the reviewed layers (commit 678e238950) to
# work/girl?_r2/final. Qwen inputs are the base layers' poses; prompts/upper_girl?.txt, boots_girlab.txt, all seed 1.
set -e
PY=${PY:-python}; export PY
L=$1; ROW=$([ "$L" = a ] && echo 39 || echo 41); W=work/girl${L}_r2; OUT=$W/final
rm -rf $OUT && mkdir -p $OUT
for n in bod lhd lho lhu rhb rhd rhu; do git show 678e238950:assets_dev/engine/icons_x2/grl$L$n.png > $OUT/grl$L$n.png; done
B=$OUT/grl${L}bod.png
bash curve_girl$L.sh $OUT
if [ "$L" = a ]; then
  "$PY" neckline_girla.py $B
  "$PY" skin_tone.py 39 $OUT --reference 232,216,248,246 --per-pixel --strength 0.8 --feather 3 \
    --box bod:187,198,236,246 bod:130,206,152,234 > /dev/null
else
  "$PY" skin_tone.py 41 $OUT --reference 212,200,244,232 --strength 0.55 \
    --box bod:225,255,300,310 lho:225,290,300,440 lhu:250,290,310,420 lhd:250,290,310,430 > /dev/null
  "$PY" skin_tone.py 41 $OUT --reference 212,200,244,232 --strength 0.25 --box rhd:40,250,150,400 > /dev/null
  "$PY" skin_tone.py 41 $OUT --reference 232,206,248,232 --per-pixel --strength 0.7 --feather 3 \
    --box bod:180,198,234,236 bod:128,204,152,230 > /dev/null
fi
# coherent redraws: the body and pose B's arms, pose C's hand, pose A's arms (not its body: girlb got buckles there), boots
"$PY" pose_repaint.py $ROW $OUT B $W/qB2_s1.png --box 70,170,310,410 --write 80,186,304,409 --feather 6
"$PY" pose_repaint.py $ROW $OUT C $W/qC2_s1.png --box 190,236,310,436 --write 250,290,306,434 --feather 2 --only lhd
for key in rhd lho; do
  "$PY" pose_repaint.py $ROW $OUT A $W/qA_s1.png --box 40,180,300,440 --feather 2 --only $key
done
"$PY" pose_repaint.py $ROW $OUT A $W/qF_s1.png --box 100,490,260,730 --write 100,560,260,730 --feather 8 --only bod
[ -n "$RAW" ] && exit 0
bash finish_girlab.sh $ROW $OUT $L
"$PY" fill_holes.py $OUT --row $ROW > /dev/null
"$PY" check_doll.py $ROW $OUT --sheet $W/check.png
