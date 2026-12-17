#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
M=$C/rob_skeleton_claude/references_hd/reviews/work_r1/metrics.py
SK=$C/rob_skeleton_claude/references_hd
ZB=$C/rob_zombie_claude/references_hd
SW=$SK/reviews/work_r1
ZW=$ZB/reviews/work_r1/m1_20261212
BODY="00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png"
HEAD="01_front.png 02_back.png 03_left.png 04_right.png"
python3 $M $SK $C/mm7_m398_claude/references_hd $SW skA $BODY
python3 $M $SK/tier_b $C/mm7_m398_claude/references_hd $SW skB $BODY
python3 $M $SK/tier_c $C/mm7_m398_claude/references_hd $SW skC $BODY
python3 $M $SK/head $C/rise_of_baa/work_l1/head_bases/mm7_m398_claude $SW skHA $HEAD
python3 $M $SK/head/tier_b $C/rise_of_baa/work_l1/head_bases/mm7_m398_claude $SW skHB $HEAD
python3 $M $SK/head/tier_c $C/rise_of_baa/work_l1/head_bases/mm7_m398_claude $SW skHC $HEAD
python3 $M $ZB/tier_a $C/mm7_m438_claude/references_hd $ZW zA $BODY
python3 $M $ZB/tier_b $C/mm7_m438_claude/references_hd $ZW zB $BODY
python3 $M $ZB/head/tier_a $C/rise_of_baa/work_l1/head_bases/mm7_m438_claude $ZW zHA $HEAD
python3 $M $ZB/head/tier_b $C/rise_of_baa/work_l1/head_bases/mm7_m438_claude $ZW zHB $HEAD
