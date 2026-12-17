#!/bin/bash
# Full-resolution hair crops: base, A, B, C for each view.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_titan_claude/references_hd/reviews/work_r2/sheet.py
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_ghoul_claude/references_hd/reviews/work_r2
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_ghoul_claude/references_hd
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_claude/references_hd
python3 $S $W/hair_00.png 520 --crop 380,0,720,520 $B/00_three_quarter.png $R/00_three_quarter.png $R/tier_b/00_three_quarter.png $R/tier_c/00_three_quarter.png
python3 $S $W/hair_01.png 420 --crop 380,120,660,540 $B/01_front.png $R/01_front.png $R/tier_b/01_front.png $R/tier_c/01_front.png
python3 $S $W/hair_02.png 560 --crop 330,20,700,580 $B/02_back.png $R/02_back.png $R/tier_b/02_back.png $R/tier_c/02_back.png
python3 $S $W/hair_03.png 520 --crop 400,70,700,590 $B/03_left.png $R/03_left.png $R/tier_b/03_left.png $R/tier_c/03_left.png
python3 $S $W/hair_04.png 520 --crop 340,70,640,590 $B/04_right.png $R/04_right.png $R/tier_b/04_right.png $R/tier_c/04_right.png
