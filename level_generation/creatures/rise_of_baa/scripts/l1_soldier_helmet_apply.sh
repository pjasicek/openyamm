#!/bin/bash
# Lane L1, 2026-12-10: put the Codex helmet repaints (raw/round3/0x_helmet.png) into the Soldier tier A 03/04 conform
# sources (head region only, with the edit's alpha), then conform both views again.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_soldier_claude/references_hd
python3 $S/l1_edit_composite.py --alpha $R/raw/preconform/03_left.png $R/raw/round3/03_left_helmet.png "330,0;650,0;650,235;330,235"
python3 $S/l1_edit_composite.py --alpha $R/raw/preconform/04_right.png $R/raw/round3/04_right_helmet.png "390,0;710,0;710,235;390,235"
python3 $S/conform_to_base.py --masters $R --base $C/mm6_gua_rebuild_claude/references_hd --views 03_left.png 04_right.png \
    --note 03_left.png="helmet and hood top from the round-3 Codex repaint (review round 2: ghost dome); dropped: the gambeson's back edge below the belt" \
    --note 04_right.png="helmet and hood top from the round-3 Codex repaint (review round 2: ghost dome); dropped: the gambeson's back edge at the waist"
