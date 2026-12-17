#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 7, recruit reviews): R conform to the base outline. A 03 after the hilt edit
# (the base hilt's outline is filled from the ponytail and shoulder around it); tiers B and C so the neck band fills
# the base scarf outline (25-46 px short), C 03/04 after the neck-flap edit. Gaps the texture copy cannot fill go to a
# Codex region repaint (l1_recruit_region.sh).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$C/mm7_m226_claude/references_hd
R=$C/rob_recruit_claude/references_hd
ALL="00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png"
python3 $S/conform_to_base.py --masters $R --base $B --views 03_left.png \
    --note "03_left.png=conformed 2026-12-11 after the hilt edit (raw/fix_edit): the base hilt outline is ponytail" | cut -c1-230
for t in tier_b tier_c; do
    python3 $S/conform_to_base.py --masters $R/$t --base $B --views $ALL \
        --note "01_front.png=conformed 2026-12-11: the neck band fills the base scarf outline" | cut -c1-230
done
