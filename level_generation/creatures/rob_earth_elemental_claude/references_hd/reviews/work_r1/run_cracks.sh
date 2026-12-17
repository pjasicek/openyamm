#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
W=$C/rob_earth_elemental_claude/references_hd/reviews/work_r1
D=$C/rob_earth_elemental_claude/references_hd
B=$C/mm8_m504_claude/references_hd
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    python3 $W/cracks.py $D/$v.png $B/$v.png $W/cracks_a_$v.png
    python3 $W/cracks.py $D/tier_c/$v.png $B/$v.png
done
