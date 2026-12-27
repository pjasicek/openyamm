#!/bin/bash
# Head variants for the men on outfit variant 1: 0 = portrait laid on (no Qwen), 1-4 Qwen with the portrait (seeds
# 1-4; with the MM6 doll's head as image 3 Qwen took its blue eyes). Then the head sheet.
cd "$(dirname "$0")/.."
for m in ${@:-a b c d e f g h}; do
  W=work/men_mm6/male$m
  while [ ! -f $W/A_v_s1.png ]; do sleep 30; done
  bash men_mm6/fit_all.sh $m
  python men_mm6/head_in.py $m $W/fitA_v_s1.png $W/headP_in.png --frame $W/headA_s0.png
  for s in 1 2 3 4; do
    if [ -f $W/headP_s$s.png ]; then
      python men_mm6/head_lay.py $m $W/fitA_v_s1.png $W/headP_s$s.png $W/headA_s$s.png; continue
    fi
    python qwen_edit.py $W/headP_s$s.png prompts/men_head_blend.txt $W/headP_in.png $W/ref_portrait.png \
      --seed $s --denoise 1.0 | tail -1
    python men_mm6/head_lay.py $m $W/fitA_v_s1.png $W/headP_s$s.png $W/headA_s$s.png
  done
  python men_mm6/head_sheet.py $m $W/tafel_kopf_male$m.png
done
echo HEADS DONE
