#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
Z=$C/rob_servant_claude/references_hd/reviews/work_r3/r3_zoom.py
R=$C/rob_recruit_claude/references_hd
B=$C/mm7_m226_claude/references_hd
W=$R/reviews/work_r3
python3 -I $Z $R/tier_c/03_left.png $B/03_left.png 300 0 700 400 1.0 $W/zc03_head.png
python3 -I $Z $R/tier_c/04_right.png $B/04_right.png 324 0 724 400 1.0 $W/zc04_head.png
python3 -I $Z $R/tier_c/02_back.png $B/02_back.png 312 0 712 400 1.0 $W/zc02_head.png
python3 -I $Z $R/tier_c/01_front.png $B/01_front.png 312 0 712 400 1.0 $W/zc01_head.png
python3 -I $Z $R/tier_b/03_left.png $B/03_left.png 300 0 700 400 1.0 $W/zb03_head.png
python3 -I $Z $R/tier_b/01_front.png $B/01_front.png 312 0 712 400 1.0 $W/zb01_head.png
python3 -I $Z $R/03_left.png $B/03_left.png 300 0 700 400 1.0 $W/za03_head.png
python3 -I $Z $R/01_front.png $B/01_front.png 312 0 712 400 1.0 $W/za01_head.png
python3 -I $Z $R/tier_c/00_three_quarter.png $B/00_three_quarter.png 100 0 950 1536 0.55 $W/zc00.png
