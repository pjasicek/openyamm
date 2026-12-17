#!/bin/bash
# usage: run_flat.sh <references_hd dir> <work dir>
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_drake_claude/references_hd/reviews/work_r1/flat.py
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    python3 "$S" "$1/$v.png" "$2/flat_$v.png"
done
