#!/bin/bash
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/rise_of_baa/native
P=$C/rob_griffin_claude/references_hd/reviews/work_r2/prep.py
python3 $P $C/rob_griffin_claude/references_hd $C/mm7_m258_claude/references_hd $N/xm1082 $C/rob_griffin_claude/references_hd/reviews/work_r2/tier_a
python3 $P $C/rob_griffin_claude/references_hd/tier_c $C/mm7_m258_claude/references_hd $N/xm1084 $C/rob_griffin_claude/references_hd/reviews/work_r2/tier_c
python3 $P $C/rob_roc_claude/references_hd $C/mm8_m552_claude/references_hd $N/xm1193 $C/rob_roc_claude/references_hd/reviews/work_r2/tier_a
python3 $P $C/rob_roc_claude/references_hd/tier_c $C/mm8_m552_claude/references_hd $N/xm1195 $C/rob_roc_claude/references_hd/reviews/work_r2/tier_c
python3 $P $C/rob_hydra_claude/references_hd $C/mm7_m266_claude/references_hd $N/xm1088 $C/rob_hydra_claude/references_hd/reviews/work_r2/tier_a
