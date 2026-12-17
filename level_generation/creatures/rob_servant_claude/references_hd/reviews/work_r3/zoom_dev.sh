#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
Z=$C/rob_servant_claude/references_hd/reviews/work_r3/r3_zoom.py
D=$C/rob_devotee_claude/references_hd
B=$C/mm6_sor1_codex/references_hd
W=$D/reviews/work_r3
python3 -I $Z $D/04_right.png $B/04_right.png 330 0 730 400 1.0 $W/z04_head.png
python3 -I $Z $D/03_left.png $B/03_left.png 290 0 690 400 1.0 $W/z03_head.png
S=$C/rob_servant_claude/references_hd
SB=$C/mm7_m274_claude/references_hd
SW=$S/reviews/work_r3
python3 -I $Z $S/01_front.png $SB/01_front.png 100 80 924 1500 0.55 $SW/z01.png
