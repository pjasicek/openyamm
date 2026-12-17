#!/bin/bash
# Lane L1, 2026-12-11: L2's round 2 of the Executioner head masters: fix 01, 00, 04, 02 from their round 1 masters
# through the part-ID masks, re-mirror 03 from the fixed 04 and fix it against its own mask, then run L2's checker
# (overlays into rise_of_baa/work_l1/exec_headfix/after/) and the alpha checks.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
X=$C/rob_executioner_claude
R=$X/references_hd/head
D=$C/rise_of_baa/work_l1/exec_headfix
for v in 01_front 00_three_quarter 04_right; do
    python3 $S/l1_exec_parts_fix.py $v
done
python3 $S/l1_exec_parts_fix.py 02_back --no-ear-warp
python3 $S/l1_mirror_view.py $R/04_right.png $D/03_left_from_04.png
python3 $S/l1_exec_parts_fix.py 03_left --src $D/03_left_from_04.png
python3 $X/scripts/head_parts_check.py $R $D/after
for v in 01_front 00_three_quarter 03_left 02_back 04_right; do
    python3 $S/l1_fit_overlay.py $R/$v.png $R/input_renders/$v.png $D/after/fit_$v.png | sed 's|.*/||'
    python3 $S/alpha_holes.py $R/$v.png | head -1 | sed 's|.*/||'
done
python3 $S/l1_interior_alpha.py $R/01_front.png $R/00_three_quarter.png $R/03_left.png $R/02_back.png $R/04_right.png
