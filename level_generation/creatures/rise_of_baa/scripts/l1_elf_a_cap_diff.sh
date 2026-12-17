#!/bin/bash
# Lane L1, 2026-12-11 (elf A cap repaint): outline of the fix 1 head masters against L7's cap renders (flat cap), per
# view, into rise_of_baa/work_l1/elf_a_cap/fit_<view>.png (grey both, red render only, blue master only), and a sheet.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
E=$C/rob_corrupted_elf_claude
M=$E/references_hd/heads/masters/a/head
F=$E/work/heads/cap_views_v2/flat
W=$C/rise_of_baa/work_l1/elf_a_cap
mkdir -p $W
FITS=()
for v in 01_front 00_three_quarter 03_left 02_back 04_right; do
    python3 $S/l1_fit_overlay.py $M/$v.png $F/$v.png $W/fit_$v.png | sed 's|.*/||'
    FITS+=("$W/fit_$v.png")
done
python3 $S/l1_crop.py $W/fit_sheet.png 0 0 1254 1254 0.32 "${FITS[@]}"
