#!/bin/bash
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
W=$C/rob_harpy_claude/references_hd/reviews/work_r2
P=$C/rob_harpy_claude/references_hd
B=$C/mm7_m262_claude/references_hd
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
  python3 $W/crop.py $W/torso_$v.png 700 448,180,1088,760 $B/$v.png $P/$v.png $P/tier_b/$v.png $P/tier_c/$v.png
  python3 $W/crop.py $W/legs_$v.png 500 448,560,1088,1024 $B/$v.png $P/$v.png $P/tier_b/$v.png $P/tier_c/$v.png
done
python3 $W/crop.py $W/cback_head.png 700 850,40,1150,340 $B/02_back.png $P/tier_c/raw/preconform/02_back.png $P/tier_c/02_back.png $P/tier_b/02_back.png
