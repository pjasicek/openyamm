#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
Z=$C/rob_servant_claude/references_hd/reviews/work_r3/r3_zoom.py
X=$C/rob_crossbowman_claude/references_hd
W=$X/reviews/work_r3
for t in a b c; do
  if [ $t = a ]; then D=$X; else D=$X/tier_$t; fi
  python3 -I $Z $D/01_front.png - 200 250 830 900 0.7 $W/z${t}_01_torso.png
  python3 -I $Z $D/02_back.png - 200 250 830 900 0.7 $W/z${t}_02_torso.png
  python3 -I $Z $D/03_left.png - 330 250 760 900 0.7 $W/z${t}_03_torso.png
  python3 -I $Z $D/04_right.png - 300 250 730 900 0.7 $W/z${t}_04_torso.png
  python3 -I $Z $D/01_front.png - 380 0 660 260 1.0 $W/z${t}_01_head.png
done
