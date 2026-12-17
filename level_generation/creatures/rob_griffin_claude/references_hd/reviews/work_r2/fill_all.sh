#!/bin/bash
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
P=$C/rob_griffin_claude/references_hd/reviews/work_r2/fillcrops.py
python3 $P $C/rob_griffin_claude/references_hd $C/mm7_m258_claude/references_hd $C/rob_griffin_claude/references_hd/reviews/work_r2/tier_a
python3 $P $C/rob_griffin_claude/references_hd/tier_c $C/mm7_m258_claude/references_hd $C/rob_griffin_claude/references_hd/reviews/work_r2/tier_c
python3 $P $C/rob_roc_claude/references_hd $C/mm8_m552_claude/references_hd $C/rob_roc_claude/references_hd/reviews/work_r2/tier_a
python3 $P $C/rob_roc_claude/references_hd/tier_c $C/mm8_m552_claude/references_hd $C/rob_roc_claude/references_hd/reviews/work_r2/tier_c
python3 $P $C/rob_hydra_claude/references_hd $C/mm7_m266_claude/references_hd $C/rob_hydra_claude/references_hd/reviews/work_r2/tier_a
