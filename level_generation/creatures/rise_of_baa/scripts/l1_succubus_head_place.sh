#!/bin/bash
# Lane L1, 2026-12-11 (item 21): put the Succubus's raw head returns in place as the view files (Codex had already
# masked them with the base alpha), then conform with l1_head15_finish.py and write the sheet.
set -eu
H=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_succubus_claude/references_hd/head
for v in 01_front 02_back 03_left 04_right; do
    cp $H/raw/head_a_$v.png $H/$v.png
done
python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_head15_finish.py succubus
