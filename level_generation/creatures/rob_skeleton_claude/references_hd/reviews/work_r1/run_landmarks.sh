#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
L=$C/rob_skeleton_claude/references_hd/reviews/work_r1/landmarks.py
SW=$C/rob_skeleton_claude/references_hd/reviews/work_r1
ZW=$C/rob_zombie_claude/references_hd/reviews/work_r1/m1_20261212
SB=$C/rise_of_baa/work_l1/head_bases/mm7_m398_claude/01_front.png
ZB=$C/rise_of_baa/work_l1/head_bases/mm7_m438_claude/01_front.png
SBOX="eyeImgL:380,690,615,850 eyeImgR:615,690,850,850 nose:560,780,710,920 mouth:480,930,770,1040"
ZBOX="eyeImgL:460,490,645,590 eyeImgR:645,490,830,590 nose:570,590,720,710 mouth:530,730,770,820"
for t in head head/tier_b head/tier_c; do
  echo "skeleton $t"
  python3 $L $SB $C/rob_skeleton_claude/references_hd/$t/01_front.png $SW/lm_${t//\//_} $SBOX
done
for t in tier_a tier_b; do
  echo "zombie $t"
  python3 $L $ZB $C/rob_zombie_claude/references_hd/head/$t/01_front.png $ZW/lm_$t $ZBOX
done
