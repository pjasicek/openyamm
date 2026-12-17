#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 19): rebuild the three tiers' gate sheets after the haze clean, and one sheet of
# the three tiers' 1K head views (front, left, back, right per row) in references_hd/head_sheet.png.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
A=$C/rob_plate_woman_n_claude/references_hd
for t in . tier_b tier_c; do
    bash $S/l1_plate_n_finish.sh $t | grep -E "holes>=50px [1-9]|sheet"
done
W=$C/rise_of_baa/work_l1/fix
for t in head tier_b/head tier_c/head; do
    n=$(echo $t | tr / _)
    python3 $S/l1_crop.py $W/pn_$n.png 0 0 1024 1024 0.4 $A/$t/01_front.png $A/$t/03_left.png $A/$t/02_back.png \
        $A/$t/04_right.png > /dev/null
done
python3 $S/l1_stack_sheets.py $A/head_sheet.png 1664 $W/pn_head.png $W/pn_tier_b_head.png $W/pn_tier_c_head.png
