#!/bin/bash
# Lane L1 batch 2: gate step for an R tier.
#     l1_r_gate.sh <family> <. | tier_b | tier_c> <maestro set> <run1 | run2>
# run1: zero RGB under alpha 0 of 00, alpha holes, raw IoU of 00 against the base 00, a 00 + base + Maestro sheet.
# run2: rank every run2 draft per view by IoU after the uniform fit (l1_fit_candidates.py), then (separately, after
#       Claude picks) outline_fit.py --apply, gate sheet with the fit row.
set -u
FAM=$1
SUB=$2
SET=$3
RUN=$4
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$(python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_r_base.py "$FAM") || exit 2
R=$C/rob_${FAM}_claude/references_hd
[ "$SUB" != "." ] && R=$R/$SUB
N=$C/rise_of_baa/native/$SET/standing_views.png
if [ "$RUN" = "run1" ]; then
    python3 $S/zero_clear_rgb.py $R/00_three_quarter.png | grep -v "^  "
    python3 $S/alpha_holes.py $R/00_three_quarter.png | head -4
    python3 $S/l1_fit_candidates.py $B/00_three_quarter.png $R/00_three_quarter.png
    python3 $S/prop_sheet.py $R/raw/run1_gate.png --native $N --masters $B/00_three_quarter.png $R/00_three_quarter.png \
        --h 700 > /dev/null
    echo "sheet $R/raw/run1_gate.png"
else
    for v in 01_front 02_back 03_left 04_right; do
        echo "== $v (selected $(sha256sum $R/$v.png | cut -c1-8))"
        python3 $S/l1_fit_candidates.py $B/$v.png $R/$v.png $R/raw/run2_*${v}*.png 2>&1 | grep -v Traceback
    done
fi
