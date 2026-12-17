#!/bin/bash
# Full-height views per tier (00, 01, 02 at full height; 03 and 04 cropped to the figure).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_titan_claude/references_hd/reviews/work_r2/sheet.py
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_ghoul_claude/references_hd/reviews/work_r2
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_ghoul_claude/references_hd
for T in a b c; do
  if [ $T = a ]; then D=$R; else D=$R/tier_$T; fi
  python3 $S $W/body_${T}_fb.png 1536 --crop 150,0,870,1536 $D/00_three_quarter.png $D/01_front.png $D/02_back.png
  python3 $S $W/body_${T}_sides.png 1536 --crop 320,0,720,1536 $D/03_left.png $D/04_right.png
done
