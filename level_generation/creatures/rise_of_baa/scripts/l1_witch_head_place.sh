#!/bin/bash
# Lane L1, 2026-12-11 (item 18): put the witch's tier B raw head returns in place as the view files, then conform
# both tiers (A was placed before tier B ran, as its input) and write the sheet.
set -eu
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_witch_claude/references_hd/head
for v in 01_front 02_back 03_left 04_right; do
    cp $W/tier_b/raw/head_b_$v.png $W/tier_b/$v.png
done
python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_head15_finish.py witch
