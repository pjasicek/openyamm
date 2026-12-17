#!/bin/bash
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_djinn_claude/references_hd
HB=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm6_djn_claude
S=$W/reviews/work_r3/band_shift.py
for t in head head/tier_b head/tier_c; do
  echo "== $t eyes";  python3 $S $HB/01_front.png $W/$t/01_front.png 420,560,840,700
  echo "== $t nose";  python3 $S $HB/01_front.png $W/$t/01_front.png 520,700,740,800
  echo "== $t mouth"; python3 $S $HB/01_front.png $W/$t/01_front.png 480,800,780,900
  echo "== $t side eye"; python3 $S $HB/03_left.png $W/$t/03_left.png 250,520,560,720
done
H=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_harpy_claude/references_hd
HH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m262_claude
for t in head head/tier_b head/tier_c; do
  echo "== harpy $t eyes"; python3 $S $HH/01_front.png $H/$t/01_front.png 420,420,840,560
  echo "== harpy $t mouth"; python3 $S $HH/01_front.png $H/$t/01_front.png 480,620,780,740
done
