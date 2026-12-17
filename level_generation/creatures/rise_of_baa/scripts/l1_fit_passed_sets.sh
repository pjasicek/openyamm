#!/bin/bash
# Lane L1, 2026-12-10: coordinator's fit rule on the sets that passed review round 1 (pure resample, no regeneration):
# Soldier tier C (R, base mm6_gua) and winged priest tier A (V, base mm6_cle). Then the gate sheets with the fit row.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
python3 $S/outline_fit.py --masters $C/rob_soldier_claude/references_hd/tier_c \
    --base $C/mm6_gua_rebuild_claude/references_hd --kind r --apply | grep -v "^    "
python3 $S/gate_sheet.py --masters $C/rob_soldier_claude/references_hd/tier_c \
    --native $C/rise_of_baa/native/xm1207/standing_views.png --base $C/mm6_gua_rebuild_claude/references_hd --fit \
    --title "tier C Lieutenant (fitted)" | grep -v "^  0"
python3 $S/outline_fit.py --masters $C/rob_winged_priest_claude/references_hd \
    --base $C/mm6_cle_claude/references_hd --kind v --apply | grep -v "^    "
python3 $S/gate_sheet.py --masters $C/rob_winged_priest_claude/references_hd \
    --native $C/rise_of_baa/native/xm1016/standing_views.png --base $C/mm6_cle_claude/references_hd --fit \
    --title "tier A Apostle (fitted)" | grep -v "^  0"
sha256sum $C/rob_soldier_claude/references_hd/tier_c/0*.png $C/rob_winged_priest_claude/references_hd/0*.png
