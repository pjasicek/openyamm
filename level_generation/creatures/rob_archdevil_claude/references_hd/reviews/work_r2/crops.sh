#!/bin/bash
A=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archdevil_claude/references_hd
O=$A/reviews/work_r2
T=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_witch_claude/references_hd/reviews/work_r2/tools.py
python3 -I $T crop $A/01_front.png $O/c01_tabard.png 300,620,720,1120 1
python3 -I $T crop $A/02_back.png $O/c02_tabard.png 300,620,720,1120 1
python3 -I $T crop $A/01_front.png $O/c01_hand_r.png 60,780,260,1000 1.5
python3 -I $T crop $A/01_front.png $O/c01_hand_l.png 760,780,960,1000 1.5
python3 -I $T crop $A/01_front.png $O/c01_feet.png 250,1360,800,1510 1
