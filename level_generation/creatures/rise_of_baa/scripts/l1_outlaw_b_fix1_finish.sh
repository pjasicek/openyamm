#!/bin/bash
# Lane L1, 2026-12-11 (Outlaw no-cloak review r1): after tier B's fix 1, conform and rebuild nocloak_b/gate_sheet.png,
# build the before/after sheets in nocloak_b/review1/, measure the mail and legging colours, hash the masters.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_outlaw_claude/references_hd/nocloak_b
P=$R/raw/before_fix1
bash $S/l1_outlaw_nocloak_finish.sh b
cp $R/gate_sheet.png $R/review1/gate_sheet_after.png
python3 $S/l1_stack_sheets.py $R/review1/before_after_gate.png 2560 $R/review1/gate_sheet_before.png \
    $R/review1/gate_sheet_after.png
python3 $S/l1_crop.py $R/review1/before_after_front.png 200 250 830 1100 0.5 $P/00_three_quarter.png \
    $R/00_three_quarter.png $P/01_front.png $R/01_front.png
python3 $S/l1_crop.py $R/review1/before_after_back_sides.png 200 250 830 1100 0.5 $P/02_back.png $R/02_back.png \
    $P/03_left.png $R/03_left.png $P/04_right.png $R/04_right.png
python3 $S/l1_colour_probe.py 0 120 190 420 $C/rise_of_baa/native/xm1209/standing_views.png
python3 $S/l1_colour_probe.py 150 450 880 1250 $P/01_front.png $R/01_front.png $R/02_back.png
sha256sum $R/0*.png | cut -c1-8,65- | sed 's|.*references_hd/||'
