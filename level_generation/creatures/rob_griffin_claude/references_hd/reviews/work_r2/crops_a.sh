#!/bin/bash
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R=$C/rob_griffin_claude/references_hd
W=$R/reviews/work_r2
B=$C/mm7_m258_claude/references_hd
python3 $W/crop.py $W/tier_a/head_00.png 360 240 720 620 1 $B/00_three_quarter.png $R/00_three_quarter.png $R/tier_c/00_three_quarter.png
python3 $W/crop.py $W/tier_a/head_01.png 600 200 940 580 1 $B/01_front.png $R/01_front.png $R/tier_c/01_front.png
python3 $W/crop.py $W/tier_a/head_03.png 180 280 600 640 1 $B/03_left.png $R/03_left.png $R/tier_c/03_left.png
python3 $W/crop.py $W/tier_a/head_04.png 1100 300 1500 620 1 $B/04_right.png $R/04_right.png $R/tier_c/04_right.png
