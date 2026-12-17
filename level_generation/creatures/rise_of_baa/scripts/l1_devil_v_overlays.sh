#!/bin/bash
# Lane L1, 2026-12-11: the Archdevil and Executioner masters overlaid on the devil masters (red: the devil outline),
# view by view, tiled per family into rise_of_baa/work_l1/b3/ov_<family>_all.png.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W=$C/rise_of_baa/work_l1/b3
for f in archdevil executioner; do
    L=()
    for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
        python3 $S/l1_overlay_grid.py $C/rob_${f}_claude/references_hd/$v.png $C/rob_devil_claude/references_hd/$v.png \
            $W/ov_${f}_$v.png 0 0 1024 1536 > /dev/null
        L+=($W/ov_${f}_$v.png)
    done
    python3 $S/l1_crop.py $W/ov_${f}_all.png 0 0 1024 1536 0.38 "${L[@]}"
done
