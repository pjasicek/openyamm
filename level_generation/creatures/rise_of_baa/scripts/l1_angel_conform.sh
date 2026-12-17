#!/bin/bash
# Lane L1 batch 3 (coordinator, 2026-12-10): the Fallen Angel 00 stayed off the base pose after its one Codex
# correction; conform it to the base 00 by the uniform fit (done: raw/prefit/) and the elastic warp / texture copy,
# keeping the variant's own shapes where the brief changes the base: the long hair (the helmet crest is dropped) and
# the robe over the legs. Polygons read from rise_of_baa/work_l1/b3/angel_grid.png (l1_overlay_grid.py).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_fallen_angel_claude/references_hd
python3 $S/conform_to_base.py --masters $R --base $C/mm7_m150_claude/references_hd --views 00_three_quarter.png \
    --keep-poly "655,50;800,50;835,240;830,300;655,300;650,230" \
    --keep-poly "600,455;850,455;860,620;895,700;930,880;930,985;530,985;530,900;585,880;585,700;590,620" \
    --keep-poly "850,596;872,596;872,628;850,628" \
    --note 00_three_quarter.png="kept as drawn (V changes): the hair in place of the helmet and crest, the robe over the legs and the bare feet under it (feet within about 20 px of the base feet); a 56 px speck of the base outline at 860,604 left empty; conformed: wings, arms, hands, torso"
python3 $S/l1_overlay_grid.py $R/00_three_quarter.png $C/mm7_m150_claude/references_hd/00_three_quarter.png \
    $C/rise_of_baa/work_l1/b3/angel_conformed.png
