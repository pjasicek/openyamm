#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
P=$C/rob_blooddrinker_claude/references_hd
B=$C/mm8_m468_claude/references_hd
W=$P/reviews/work_r3
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
  python3 $W/r3_check.py $W $P/$v.png $B/$v.png
done
for v in 00_three_quarter 01_front 02_back; do
  python3 $W/r3_check.py $W $P/prop_wings/$v.png
done
