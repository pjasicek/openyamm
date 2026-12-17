#!/bin/bash
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
CR=$C/rob_harpy_claude/references_hd/reviews/work_r2/crop.py
W=$C/rob_djinn_claude/references_hd/reviews/work_r2
P=$C/rob_djinn_claude/references_hd
B=$C/mm6_djn_claude/references_hd
python3 $CR $W/face_03.png 600 180,0,620,440 $B/03_left.png $P/03_left.png $P/tier_b/03_left.png $P/tier_c/03_left.png
python3 $CR $W/face_04.png 600 420,0,860,440 $B/04_right.png $P/04_right.png $P/tier_b/04_right.png $P/tier_c/04_right.png
python3 $CR $W/face_01.png 600 300,0,720,420 $B/01_front.png $P/01_front.png $P/tier_b/01_front.png $P/tier_c/01_front.png
python3 $CR $W/arms_01.png 500 0,500,1024,900 $B/01_front.png $P/01_front.png $P/tier_b/01_front.png $P/tier_c/01_front.png
python3 $CR $W/m_views0.png 500 0,0,130,395 $C/rise_of_baa/native/xm1067/standing_views.png $C/rise_of_baa/native/xm1068/standing_views.png
python3 $CR $W/m_c_view0.png 500 0,0,220,265 $C/rise_of_baa/native/xm1069/standing_views.png
