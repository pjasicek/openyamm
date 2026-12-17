#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
Z=$C/rob_servant_claude/references_hd/reviews/work_r3/r3_zoom.py
P=$C/rob_prophet_claude/references_hd
B=$C/mm7_m174_claude/references_hd
W=$P/reviews/work_r3
python3 -I $Z $P/00_three_quarter.png $B/00_three_quarter.png 100 0 924 1536 0.6 $W/z00.png
python3 -I $Z $P/04_right.png $B/04_right.png 150 0 874 1536 0.6 $W/z04.png
python3 -I $Z $P/02_back.png $B/02_back.png 150 0 874 1536 0.6 $W/z02.png
python3 -I $Z $P/03_left.png $B/03_left.png 150 0 874 1536 0.6 $W/z03.png
python3 -I $Z $P/01_front.png $B/01_front.png 150 0 874 1536 0.6 $W/z01.png
