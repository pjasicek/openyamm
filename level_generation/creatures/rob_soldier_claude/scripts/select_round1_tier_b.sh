#!/bin/bash
# Soldier tier B, review round 1 (2026-12-10): Codex kept the first-selection 01 and 02 because no draft reached
# IoU 0.95 unfitted. Claude ranks by IoU after the coordinator's uniform-scale fit (l1_fit_candidates.py):
#   01: selection1 0.911, run2c draft1 0.925, draft2 0.928 -> draft2 (still below 0.95: reported, not passed)
#   02: selection1 0.947, run2c draft1 0.949, draft2 0.955 -> draft2
# 03, 04: Codex picked the corrective drafts (0.965, 0.974) but they paint SHOES where 01, 02 and 00 have tall boots;
# the first drafts keep the boots and pass too (0.956, 0.962) -> draft1. Then fit all five views (from the
# selected raw returns, not from an earlier fitted file) and rebuild the gate sheet.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R=$C/rob_soldier_claude/references_hd/tier_b
S=$C/rise_of_baa/scripts
cp "$R/raw/run2c_01_front_draft2_corrective.png" "$R/01_front.png"
cp "$R/raw/run2c_02_back_draft2_corrective.png" "$R/02_back.png"
cp "$R/raw/run2c_03_left_draft1.png" "$R/03_left.png"
cp "$R/raw/run2c_04_right_draft1.png" "$R/04_right.png"
cp "$R/raw/prefit/00_three_quarter.png" "$R/00_three_quarter.png"
rm -f "$R/raw/prefit/01_front.png" "$R/raw/prefit/02_back.png" "$R/raw/prefit/03_left.png" "$R/raw/prefit/04_right.png"
python3 $S/outline_fit.py --masters $R --base $C/mm6_gua_rebuild_claude/references_hd --kind r --apply \
    --overlay $R/raw/outline_fit_overlay.png | grep -v "^    "
python3 $S/alpha_holes.py $R/0*.png | grep -v "^  "
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/xm1206/standing_views.png \
    --base $C/mm6_gua_rebuild_claude/references_hd --fit --title "tier B Guard (round 1, fitted)" | grep -v "^  0"
sha256sum $R/0*.png
