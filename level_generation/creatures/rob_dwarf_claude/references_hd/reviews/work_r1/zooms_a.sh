#!/bin/bash
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_claude/references_hd
Z=$W/reviews/work_r1/zoom.py
O=$W/reviews/work_r1
for t in A B C; do
  case $t in A) D=$W;; B) D=$W/tier_b;; C) D=$W/tier_c;; esac
  for v in 01_front 02_back 03_left 04_right; do
    python3 $Z $D/$v.png $B/$v.png 0 0 1024 1536 $O/z_${t}_${v}_full.png 0.6
    python3 $Z $D/$v.png $B/$v.png 150 900 900 1500 $O/z_${t}_${v}_legs.png 1.0
    python3 $Z $D/$v.png $B/$v.png 200 0 850 700 $O/z_${t}_${v}_head.png 1.0
  done
done
