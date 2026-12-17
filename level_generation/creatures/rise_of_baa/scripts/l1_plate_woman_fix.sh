#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 5, plate woman reviews): tier B's crest as the blue-steel eagle of 02 in
# 00/01/03/04 (Codex edits in raw/fix_edit, taken with their own outline inside the helmet-top box, then the R conform
# to the base outline cuts what lies outside and fills what the base shows); tier C's 02 conformed so the torso fills
# the two unpainted bands under the arms.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$C/mm7_m230_claude/references_hd
R=$C/rob_plate_woman_claude/references_hd
BOX="300,0;724,0;724,200;300,200"
python3 $S/l1_edit_composite.py --alpha $R/tier_b/00_three_quarter.png $R/tier_b/raw/fix_edit/00_three_quarter.png "$BOX"
python3 $S/l1_edit_composite.py --alpha $R/tier_b/01_front.png $R/tier_b/raw/fix_edit/01_front.png "$BOX"
python3 $S/l1_edit_composite.py --alpha $R/tier_b/raw/preconform/03_left.png $R/tier_b/raw/fix_edit/03_left.png "$BOX"
python3 $S/l1_edit_composite.py --alpha $R/tier_b/raw/preconform/04_right.png $R/tier_b/raw/fix_edit/04_right.png "$BOX"
N="conformed 2026-12-11 after the crest edit (raw/fix_edit): the blue-steel eagle of 02"
python3 $S/conform_to_base.py --masters $R/tier_b --base $B --views 00_three_quarter.png 01_front.png 03_left.png 04_right.png \
    --note "00_three_quarter.png=$N" --note "01_front.png=$N" --note "03_left.png=$N" --note "04_right.png=$N" | cut -c1-230
python3 $S/conform_to_base.py --masters $R/tier_c --base $B --views 02_back.png \
    --note "02_back.png=conformed 2026-12-11: the torso fills the two bands under the arms" | cut -c1-230
