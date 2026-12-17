#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/rise_of_baa/native
S=$C/rob_succubus_claude/references_hd
W=$C/rob_witch_claude/references_hd
O=$S/reviews/work_r2
T=$C/rob_witch_claude/references_hd/reviews/work_r2/tools.py
python3 -I $T up $N/xm1222/standing_views.png $O/native_1222.png 4
python3 -I $T up $N/xm1222/attack_front.png $O/attack_1222.png 3
python3 -I $T alpha $S/0*.png
python3 -I $C/rob_witch_claude/references_hd/reviews/work_r2/alpha_hist.py $S/0*.png
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
  python3 -I $T bg $S/$v.png $O/s_$v.png 0.66
  python3 -I $T overlay $W/$v.png $S/$v.png $O/ov_$v.png
done
python3 -I $O/iou_below.py
