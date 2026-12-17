#!/bin/bash
# Lane L1, 2026-12-11 (elf A cap repaint): each fix 1 master with the cap render's outline (red) and a 50 px grid,
# into rise_of_baa/work_l1/elf_a_cap/grid_<view>.png, for choosing the face anchors and the garment zone.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
E=$C/rob_corrupted_elf_claude
M=$E/references_hd/heads/masters/a/head
F=$E/work/heads/cap_views_v2/flat
W=$C/rise_of_baa/work_l1/elf_a_cap
for v in 01_front 00_three_quarter 03_left 02_back 04_right; do
    python3 $S/l1_overlay_grid.py $M/$v.png $F/$v.png $W/grid_$v.png > /dev/null
done
python3 $S/l1_crop.py $W/grid_sheet_a.png 0 0 1254 1254 0.6 $W/grid_01_front.png $W/grid_00_three_quarter.png
python3 $S/l1_crop.py $W/grid_sheet_b.png 0 0 1254 1254 0.6 $W/grid_04_right.png $W/grid_02_back.png
