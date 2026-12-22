#!/bin/bash
# girld (row 45): dirndl blouse, leather bodice, green trousers. Rebuilds work/girld_orig/final from the Qwen paintings
# kept in work/girld_orig: L_1_mag.png (head with both plaits), tA_mag.png (outfit), bust_1.png (sharpened blouse),
# head_seed8.png (head from the portrait: prompts/hair_girld.txt on girld/portrait_in.py's picture, seed 8), hipg_1.png
# (hip without the hand), armA_1.png (open arm in one piece). Run in this folder. The README, "girld", describes each
# step.
set -e
PY=${PY:-python}; export PY PYTHONPATH=.
W=work/girld_orig; F=$W/final
"$PY" girld/target.py > /dev/null
"$PY" fit_warp.py $W/L_1_mag.png $W/poses/mask_A.png $W/fitL.png --rigid 392,185,72,92 > /dev/null &
"$PY" fit_warp.py $W/tA_mag.png $W/poses/mask_A.png $W/fitT.png --rigid 392,185,72,92 > /dev/null
wait
"$PY" girld/join.py
"$PY" girld/golden.py $W/head_seed8.png $W/head_seed8_gold.png > /dev/null
"$PY" girld/assemble.py
rm -rf $F && cp -r $W/asm $F
"$PY" pose_repaint.py 45 $F B $W/hipg_1.png --box 160,290,288,450 --write 200,338,262,440 --feather 5 --only bod
"$PY" girld/tone.py $F
"$PY" elbow_seam.py 45 $F > /dev/null
"$PY" pose_repaint.py 45 $F A $W/armA_1.png --box 222,244,302,444 --write 238,270,302,444 --feather 3
"$PY" girld/finish.py $F
"$PY" girld/elbow_again.py $F
"$PY" soft_edge.py 45 $F
"$PY" fill_holes.py $F --row 45 > /dev/null
"$PY" girld/touch.py $F
"$PY" check_doll.py 45 $F --sheet $W/check.png
