#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_harpy_claude/references_hd/reviews/work_r3/check_r3.py
B=$C/mm6_djn_claude/references_hd
HB=$C/rise_of_baa/work_l1/head_bases/mm6_djn_claude
V="01_front.png 02_back.png 03_left.png 04_right.png"
P=$C/rob_djinn_claude/references_hd
O=$P/reviews/work_r3
echo "### A"; python3 $S $B $P $O A
echo "### B"; python3 $S $B $P/tier_b $O B
echo "### C"; python3 $S $B $P/tier_c $O C
echo "### HA"; python3 $S $HB $P/head $O HA $V
echo "### HB"; python3 $S $HB $P/head/tier_b $O HB $V
echo "### HC"; python3 $S $HB $P/head/tier_c $O HC $V
P=$C/rob_storm_elemental_claude/references_hd
O=$P/reviews/work_r3
echo "### SA"; python3 $S $B $P $O A
echo "### SC"; python3 $S $B $P/tier_c $O C
