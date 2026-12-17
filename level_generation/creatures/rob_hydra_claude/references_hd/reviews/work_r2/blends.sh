#!/bin/bash
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_hydra_claude/references_hd/reviews/work_r2/blend.py
H=$C/rob_hydra_claude/references_hd
python3 $B $C/mm7_m266_claude/references_hd/00_three_quarter.png $H/00_three_quarter.png $H/reviews/work_r2/tier_a/blend_00_heads.png 950 0 1536 520 1
python3 $B $C/mm7_m266_claude/references_hd/03_left.png $H/03_left.png $H/reviews/work_r2/tier_a/blend_03_heads.png 0 0 560 460 1
G=$C/rob_griffin_claude/references_hd
python3 $B $C/mm7_m258_claude/references_hd/00_three_quarter.png $G/tier_c/00_three_quarter.png $G/reviews/work_r2/tier_c/blend_00_head.png 380 260 800 700 1
python3 $B $C/mm7_m258_claude/references_hd/01_front.png $G/01_front.png $G/reviews/work_r2/tier_a/blend_01_body.png 450 200 1100 900 1
