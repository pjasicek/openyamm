#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/rise_of_baa/native
A=$C/rob_archdevil_claude/references_hd
D=$C/rob_devil_claude/references_hd
O=$A/reviews/work_r2
T=$C/rob_witch_claude/references_hd/reviews/work_r2/tools.py
H=$C/rob_witch_claude/references_hd/reviews/work_r2/alpha_hist.py
python3 -I $T up $N/xm1430/standing_views.png $O/native_1430.png 4
python3 -I $T up $N/xm1430/attack_front.png $O/attack_1430.png 3
python3 -I $T alpha $A/0*.png
python3 -I $H $A/0*.png
echo head
python3 -I $T alpha $A/head/0*.png $A/head/clean/0*.png
python3 -I $H $A/head/0*.png $A/head/clean/0*.png
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
  python3 -I $T bg $A/$v.png $O/a_$v.png 0.66
  python3 -I $T bg $D/$v.png $O/d_$v.png 0.66
  python3 -I $T overlay $D/$v.png $A/$v.png $O/ov_$v.png
done
