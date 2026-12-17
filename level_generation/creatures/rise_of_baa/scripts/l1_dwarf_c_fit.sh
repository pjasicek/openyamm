#!/bin/bash
# Lane L1 batch 3: dwarf tier C has no helmet (horns and spike not drawn, brief), so the full-figure fit scaled the
# body up by 1.02-1.05. Redo it from the Codex selections (raw/prefit/) with the fit on the rows below the horns only
# (--kind v --v-from 0.2), then conform the body below that band, leaving the head band as drawn (--keep-above 0.2).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_dwarf_claude/references_hd/tier_c
B=$C/mm7_m190_claude/references_hd
for v in 01_front 02_back 03_left 04_right; do
    cp $R/raw/prefit/$v.png $R/$v.png
done
mkdir -p $R/raw/prefit_full_figure_fit
python3 $S/outline_fit.py --masters $R --base $B --kind v --v-from 0.2 --apply \
    --views 01_front.png 02_back.png 03_left.png 04_right.png | grep -E "fitted|IoU"
python3 $S/conform_to_base.py --masters $R --base $B --views 01_front.png 02_back.png 03_left.png 04_right.png \
    --keep-above 0.2 \
    --note 01_front.png="head band above 0.2 as drawn (no helmet: hair in place of the dome, horns and spike dropped)" \
    --note 02_back.png="head band above 0.2 as drawn (no helmet)" \
    --note 03_left.png="head band above 0.2 as drawn (no helmet)" \
    --note 04_right.png="head band above 0.2 as drawn (no helmet)" | cut -c1-240
python3 $S/l1_clean_fit_records.py dwarf tier_c xm1033 --v-from 0.2 | tail -n 6
