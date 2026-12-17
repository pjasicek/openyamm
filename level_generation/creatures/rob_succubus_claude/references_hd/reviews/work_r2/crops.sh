#!/bin/bash
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_succubus_claude/references_hd
O=$S/reviews/work_r2
T=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_witch_claude/references_hd/reviews/work_r2/tools.py
python3 -I $T crop $S/01_front.png $O/c01_hr.png 220,700,330,850 2
python3 -I $T crop $S/01_front.png $O/c01_hl.png 700,700,810,850 2
python3 -I $T crop $S/03_left.png $O/c03_head.png 380,60,680,620 1
python3 -I $T crop $S/03_left.png $O/c03_hem.png 360,1150,700,1360 1
python3 -I $T crop $S/04_right.png $O/c04_head.png 330,20,640,560 1
python3 -I $T crop $S/01_front.png $O/c01_head.png 360,60,680,420 1
