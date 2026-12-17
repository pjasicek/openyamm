#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/rise_of_baa/native
E=$C/rob_executioner_claude/references_hd
D=$C/rob_devil_claude/references_hd
O=$E/reviews/work_r2
T=$C/rob_witch_claude/references_hd/reviews/work_r2/tools.py
H=$C/rob_witch_claude/references_hd/reviews/work_r2/alpha_hist.py
python3 -I $T up $N/xm1024/standing_views.png $O/native_1024.png 4
python3 -I $T up $N/xm1024/attack_front.png $O/attack_1024.png 3
python3 -I $T alpha $E/0*.png $E/prop_scythe/0*.png
python3 -I $H $E/0*.png $E/prop_scythe/0*.png
python3 -I $C/rob_witch_claude/references_hd/reviews/work_r2/rgb_under_zero.py $E/prop_scythe/0*.png
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
  python3 -I $T bg $E/$v.png $O/e_$v.png 0.66
  python3 -I $T overlay $D/$v.png $E/$v.png $O/ov_$v.png
done
python3 -I $O/band_offsets.py
