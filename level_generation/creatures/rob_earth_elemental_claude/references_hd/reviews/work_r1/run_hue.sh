#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_drake_claude/references_hd/reviews/work_r1/hue.py
D=$C/rob_earth_elemental_claude/references_hd
for f in $C/rise_of_baa/native/xm1037/standing_views.png $C/rise_of_baa/native/xm1038/standing_views.png $D/00_three_quarter.png $D/01_front.png $D/03_left.png $C/mm8_m504_claude/references_hd/01_front.png $C/rise_of_baa/native/xm1039/standing_views.png $D/tier_c/01_front.png; do
    python3 "$S" "$f" all
done
python3 $C/rob_earth_elemental_claude/references_hd/reviews/work_r1/lava.py $C/rise_of_baa/native/xm1039/standing_views.png
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    python3 $C/rob_earth_elemental_claude/references_hd/reviews/work_r1/lava.py $D/tier_c/$v.png
done
