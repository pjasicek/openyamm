#!/bin/bash
# Archpriest review round 1 (2026-12-10): margins of the RUN 2c views were 12-21 px (coordinator asks >= 40 top and
# bottom): pure uniform resample to 48 px margins (l1_margin_fit.py, originals kept as raw/*_premargin.png), zero the
# RGB under alpha 0, alpha holes, gate sheet.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
D=$C/rob_archpriest_claude/references_hd
S=$C/rise_of_baa/scripts
for v in 01_front 02_back 03_left 04_right; do
    python3 $S/l1_margin_fit.py $D/$v.png --margin 48
done
python3 $S/zero_clear_rgb.py $D/0*.png
python3 $S/alpha_holes.py $D/0*.png | grep -v "^  "
python3 $S/gate_sheet.py --masters $D --native $C/rise_of_baa/native/xm1003/standing_views.png \
    --title "review round 1 regeneration" | grep "png:"
sha256sum $D/0*.png
