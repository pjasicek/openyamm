#!/bin/bash
# Lane L1, 2026-12-11: before (round 1) and after (round 2) crops of the five Executioner head masters, for review,
# into rise_of_baa/work_l1/exec_headfix/r2_<view>.png.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_executioner_claude/references_hd/head
D=$C/rise_of_baa/work_l1/exec_headfix
python3 $S/l1_crop.py $D/r2_01_front.png 250 380 780 800 1.2 $R/raw/round1/01_front.png $R/01_front.png
python3 $S/l1_crop.py $D/r2_00_three_quarter.png 300 330 860 800 1.1 $R/raw/round1/00_three_quarter.png \
    $R/00_three_quarter.png
python3 $S/l1_crop.py $D/r2_03_left.png 240 330 680 800 1.2 $R/raw/round1/03_left.png $R/03_left.png
python3 $S/l1_crop.py $D/r2_02_back.png 280 380 750 780 1.2 $R/raw/round1/02_back.png $R/02_back.png
python3 $S/l1_crop.py $D/r2_04_right.png 340 330 780 800 1.2 $R/raw/round1/04_right.png $R/04_right.png
