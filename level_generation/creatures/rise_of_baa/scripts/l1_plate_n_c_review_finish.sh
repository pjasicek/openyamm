#!/bin/bash
# Lane L1, 2026-12-11 (plate woman N review r1): after tier C's targeted fixes, rebuild tier_c/gate_sheet.png, the
# before/after sheets in tier_c/review1/, re-hash the masters in creature_3d_progress.json.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_plate_woman_n_claude
R=$P/references_hd/tier_c
bash $S/l1_plate_n_finish.sh tier_c | grep -E "holes>=50px [1-9]|sheet"
cp $R/gate_sheet.png $R/review1/gate_sheet_after.png
python3 $S/l1_stack_sheets.py $R/review1/before_after_gate.png 2560 $R/review1/gate_sheet_before.png \
    $R/review1/gate_sheet_after.png
python3 $S/l1_crop.py $R/review1/before_after_profiles.png 150 40 800 760 0.6 $R/raw/pre_review/03_left.png \
    $R/03_left.png $R/raw/pre_review/04_right.png $R/04_right.png
python3 $S/l1_crop.py $R/review1/before_after_head.png 260 80 780 800 0.6 $R/head/raw/pre_review/01_front.png \
    $R/head/01_front.png $R/head/raw/pre_review/02_back.png $R/head/02_back.png
python3 $S/l1_record_masters.py $P tier_a=. tier_b=tier_b tier_c=tier_c --note kind=N_one_body \
    --note review1=tier_c_profile_pauldrons_and_head_neck_20261211 | grep tier_c
sha256sum $R/head/01_front.png $R/head/02_back.png | cut -c1-8,65- | sed 's|.*references_hd/||'
