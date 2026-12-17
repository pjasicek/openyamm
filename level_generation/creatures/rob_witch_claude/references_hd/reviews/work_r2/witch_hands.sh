#!/bin/bash
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_witch_claude/references_hd
O=$W/reviews/work_r2
T=$O/tools.py
python3 -I $T crop $W/01_front.png $O/h01_r.png 220,720,330,850 3
python3 -I $T crop $W/01_front.png $O/h01_l.png 700,720,810,850 3
python3 -I $T crop $W/00_three_quarter.png $O/h00_r.png 255,700,345,880 3
python3 -I $T crop $W/00_three_quarter.png $O/h00_l.png 690,690,780,860 3
python3 -I $T crop $W/02_back.png $O/h02_l.png 220,700,330,840 3
python3 -I $T crop $W/02_back.png $O/h02_r.png 700,700,810,840 3
python3 -I $T crop $W/03_left.png $O/h03.png 430,700,540,850 3
python3 -I $T crop $W/04_right.png $O/h04.png 480,720,580,870 3
python3 -I $T crop $W/01_front.png $O/face01.png 400,170,620,420 2.5
python3 -I $T crop $W/tier_b/01_front.png $O/bface01.png 400,170,620,420 2.5
python3 -I $T crop $W/tier_b/01_front.png $O/bh01_r.png 220,720,330,850 3
python3 -I $T crop $W/tier_b/01_front.png $O/bh01_l.png 700,720,810,850 3
