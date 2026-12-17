#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/rise_of_baa/native
W=$C/rob_witch_claude/references_hd
O=$W/reviews/work_r2
T=$O/tools.py
python3 -I $T up $N/xm1220/standing_views.png $O/native_1220.png 4
python3 -I $T up $N/xm1221/standing_views.png $O/native_1221.png 4
python3 -I $T up $N/xm1220/attack_front.png $O/attack_1220.png 3
python3 -I $T up $N/xm1221/attack_front.png $O/attack_1221.png 3
python3 -I $T alpha $W/0*.png
echo tier_b
python3 -I $T alpha $W/tier_b/0*.png
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
  python3 -I $T bg $W/$v.png $O/a_$v.png 0.66
  python3 -I $T bg $W/tier_b/$v.png $O/b_$v.png 0.66
  python3 -I $T overlay $W/$v.png $W/tier_b/$v.png $O/ov_ab_$v.png
done
