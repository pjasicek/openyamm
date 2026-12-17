#!/bin/bash
# Lane L1, 2026-12-11 (plate woman N review r1): put tier C's review fix of the profile pauldrons back into the
# pre-review views inside the shoulder region only (edit alpha taken there, so the old backward wings go).
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_plate_woman_n_claude/references_hd/tier_c
# l1_haze_clear.py restarts from an existing raw/pre_haze/<view>: move the RUN 2 backups aside first.
mkdir -p $R/raw/pre_haze_run2
for v in 03_left 04_right; do
    if [ -f $R/raw/pre_haze/$v.png ]; then
        if [ -f $R/raw/pre_haze_run2/$v.png ]; then mv $R/raw/pre_haze/$v.png $R/raw/pre_haze_prev_$v.png; else mv $R/raw/pre_haze/$v.png $R/raw/pre_haze_run2/$v.png; fi
    fi
done
cp $R/raw/pre_review/03_left.png $R/03_left.png
cp $R/raw/pre_review/04_right.png $R/04_right.png
python3 $S/l1_edit_composite.py --alpha $R/03_left.png $R/raw/review1_03_left.png \
    "612,115;770,115;770,475;425,475;425,205;540,205;540,150;612,150"
python3 $S/l1_edit_composite.py --alpha $R/04_right.png $R/raw/review1_04_right.png \
    "190,115;408,115;408,195;600,195;600,475;190,475"
python3 $S/l1_haze_clear.py $R/03_left.png $R/04_right.png
python3 $S/alpha_holes.py $R/03_left.png | head -3
python3 $S/alpha_holes.py $R/04_right.png | head -3
