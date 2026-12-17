#!/bin/bash
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_harpy_claude/references_hd/reviews/work_r2/sheets.py
python3 $S rob_harpy_claude mm7_m262_claude $C/rob_harpy_claude/references_hd/reviews/work_r2/body A tier_b tier_c
python3 $S rob_harpy_claude head:mm7_m262_claude $C/rob_harpy_claude/references_hd/reviews/work_r2/head A tier_b tier_c
python3 $S rob_djinn_claude mm6_djn_claude $C/rob_djinn_claude/references_hd/reviews/work_r2/body A tier_b tier_c
python3 $S rob_djinn_claude head:mm6_djn_claude $C/rob_djinn_claude/references_hd/reviews/work_r2/head A tier_b tier_c
python3 $S rob_storm_elemental_claude mm6_djn_claude $C/rob_storm_elemental_claude/references_hd/reviews/work_r2/body A tier_c
