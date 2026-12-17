#!/bin/bash
# Lane L1, 2026-12-11: zoomed before/after/diff crops of the Executioner head masters' mouths, horn roots and ears
# (round 1 against round 2) into rise_of_baa/work_l1/exec_headfix/z_<view>_<what>.png.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_executioner_claude/references_hd/head
D=$C/rise_of_baa/work_l1/exec_headfix
crop() {
    python3 $S/l1_crop.py $D/z_$1_$2.png $3 $4 $5 $6 $7 $R/raw/round1/$1.png $R/$1.png $D/after/$1_diff.png
}
crop 01_front mouth 450 700 580 790 3.0
crop 00_three_quarter mouth 640 700 790 790 3.0
crop 04_right mouth 640 700 780 790 3.0
crop 03_left mouth 260 700 400 790 3.0
crop 00_three_quarter root 520 480 700 640 2.4
crop 04_right ear 430 540 640 730 2.0
crop 02_back ears 230 420 800 720 1.1
