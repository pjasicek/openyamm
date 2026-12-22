#!/bin/bash
# girlc's left arm and hand (right on the picture), all poses: outline, skin, cuff, glove, fist; the thigh beside it
export PY=${PY:-python}
W=work/girlc_orig_v4b2
bash curve_girlc.sh "$1"
# the hip hand as a closed fist (prompts/fist2_girlc.txt, seed 2, denoise 0.8; the user: like the MM6 original)
"$PY" hand_shape.py 43 "$1" --key lho --from-row 396 --picture $W/whole/qF_s2.png --top 360 --scale 12 \
  --edges "384:475:661 432:443:662 480:419:662 528:400:662 576:384:662 640:371:661 688:363:659 736:370:640 768:379:616 795:389:595 818:480:520" \
  --shape "241,388 238,394 236.2,400 235,406 234.5,413 234.5,419 235.4,424 237.4,426 240,425.8 243.5,428 247,426.6 250.2,422 252.8,417.5 253.6,411 253.7,404 253.8,398 254,392"
bash dress_girlc.sh "$1"
# the weapon poses' thumb ended in a thorn; the thigh kept the mask's 2 px steps
"$PY" round_region.py 43 "$1" "$1.r" --region 252,386,270,404 --sigma 3 --level 140 --ease 2 > /dev/null
rm -rf "$1" && mv "$1.r" "$1"
"$PY" leg_outline.py 43 "$1" --box 205,300,264,480 --sigma 6 --level 140 --keep 248,290,264,316
"$PY" leg_outline.py 43 "$1" --box 100,400,264,530 --sigma 4 --level 140
"$PY" leg_outline.py 43 "$1" --box 100,330,172,430 --sigma 5 --level 140
"$PY" leg_outline.py 43 "$1" --box 100,490,150,566 --sigma 6 --level 150
# skin coloured edge pixels under the bust, left on the picture (B, C): cloth
"$PY" heal.py "$1/grlcbod.png" "$1/grlcbod.png" --box 12,168,26,182 --bright 22
# pose A: the breast's edge over the other arm's skin had pixel teeth
"$PY" skin_edge.py 43 "$1" --pose A --key rhd --box 126,254,150,282
# the drawn glove read as flat (the user, 2026-12-21: like the sword hand's or none): Qwen over it with the sword hand
# as reference (prompts/left_glove2_girlc.txt, denoise 0.8; pose A seed 3, pose B seed 2): volume, folds at the wrist
"$PY" pose_repaint.py 43 "$1" A $W/whole/qGA_s3.png --box 190,236,310,436 --write 228,306,292,436 --feather 3 --only lho
for p in B:lhu C:lhd; do
  "$PY" pose_repaint.py 43 "$1" ${p%:*} $W/whole/qGB_s2.png --box 190,236,310,436 --write 250,317,306,430 --feather 3 \
    --only ${p#*:}
done
# the collar bands' ends and the choker at the neck (the user: small faults; prompts/neck3_girlc.txt, seed 2, 0.75)
"$PY" pose_repaint.py 43 "$1" A $W/whole/qN3_s2.png --box 145,150,245,230 --write 162,184,222,220 --feather 4 --only bod
# the waist's 2 px step beside the other arm
"$PY" side_curve.py 43 "$1" --side left --points "298:143.2 304:143.8 310:144.5 316:145.2 322:145.8 330:146.2 345:146.6"
# the user's marks on girlc_ingame9: the sleeve's and the breast's outer edge, the other arm's dent under the breast,
# the collar band's end, the cuff's two ends
"$PY" side_curve.py 43 "$1" --side right --points "225:249.3 230:254.2 236:257.9 242:260.6 248:262.7 254:264.2"
"$PY" side_curve.py 43 "$1" --side left --points "222:139.8 225:136.8 228:135 232:133.7 238:133.2 245:132.9 252:132 258:131.5 263:132"
"$PY" side_curve.py 43 "$1" --side left --key rhd --points "269:131.1 276:130.2 282:129.1 289:128"
# the sleeve cuff's outer stud was a streak
"$PY" stud.py "$1/grlcbod.png" "$1/grlcbod.png" --box 131,147,145,154 --at 137.5,149.8
"$PY" touch_girlc.py "$1/grlcbod.png"
"$PY" cuff_again.py 43 "$1" --cuff 117.2,303.6,133.2,321.2,9.6 --sag 2.2
"$PY" cuff_again.py 43 "$1" --key lho --cuff 257.5,311.5,282.5,315.5,10 --sag 1.6
for key in lhu lhd; do
    "$PY" cuff_again.py 43 "$1" --key $key --cuff 258,306.5,285,305.5,10 --sag 1.4
done
