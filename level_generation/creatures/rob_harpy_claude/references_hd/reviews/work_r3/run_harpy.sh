#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_harpy_claude/references_hd/reviews/work_r3/check_r3.py
O=$C/rob_harpy_claude/references_hd/reviews/work_r3
P=$C/rob_harpy_claude/references_hd
echo "### A"; python3 $S $C/mm7_m262_claude/references_hd $P $O A
echo "### B"; python3 $S $C/mm7_m262_claude/references_hd $P/tier_b $O B
echo "### C"; python3 $S $C/mm7_m262_claude/references_hd $P/tier_c $O C
HB=$C/rise_of_baa/work_l1/head_bases/mm7_m262_claude
V="01_front.png 02_back.png 03_left.png 04_right.png"
echo "### HA"; python3 $S $HB $P/head $O HA $V
echo "### HB"; python3 $S $HB $P/head/tier_b $O HB $V
echo "### HC"; python3 $S $HB $P/head/tier_c $O HC $V
