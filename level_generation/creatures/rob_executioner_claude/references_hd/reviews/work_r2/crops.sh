#!/bin/bash
E=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1024
O=$E/reviews/work_r2
T=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_witch_claude/references_hd/reviews/work_r2/tools.py
python3 -I $T crop $E/02_back.png $O/c02_calves.png 280,1050,760,1440 0.8
python3 -I $T crop $E/03_left.png $O/c03_calves.png 340,1020,640,1440 0.8
python3 -I $T crop $E/04_right.png $O/c04_calves.png 380,1020,690,1440 0.8
python3 -I $T crop $E/00_three_quarter.png $O/c00_calves.png 280,1020,780,1440 0.8
python3 -I $T up $N/standing_views.png $O/native_1024_x8.png 8
