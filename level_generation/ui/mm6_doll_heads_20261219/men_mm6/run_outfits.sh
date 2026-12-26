#!/bin/bash
# Outfit variants pose A for the eight men: seeds 1-2 with the whole MM6 doll as image 2, 3-4 with its upper body.
cd "$(dirname "$0")/.."
for m in a b c d e f g h; do
  W=work/men_mm6/male$m
  for s in 1 2 3 4; do
    out=$W/A_v_s$s.png; [ -f $out ] && continue
    ref=$W/ref_mm6.png; [ $s -ge 3 ] && ref=$W/ref_mm6_top.png
    python qwen_edit.py $out prompts/male${m}_mm6_edit.txt $W/poses/inP_A_soft2.png $ref $W/ref_mm6_arm.png \
      --seed $s --denoise 1.0 | tail -1
  done
done
echo ALL DONE
