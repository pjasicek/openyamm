#!/bin/bash
# Soldier tier A, review round 1 (2026-12-10): pick per view the run2c draft with the best IoU after the
# coordinator's uniform-scale fit (l1_fit_candidates.py), then fit all five views and rebuild the gate sheet.
#   01: draft1 0.884, draft2 0.932 -> draft2      02: draft1 0.946, draft2 0.950 -> draft2
#   03: draft1 0.943, draft2 0.939 -> draft1      04: draft1 0.940, draft2 0.937 -> draft1
# 01, 03 and 04 stay below 0.95: reported, not passed.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R=$C/rob_soldier_claude/references_hd
S=$C/rise_of_baa/scripts
cp "$R/raw/run2c_a_01_front_draft2.png" "$R/01_front.png"
cp "$R/raw/run2c_a_02_back_draft2.png" "$R/02_back.png"
cp "$R/raw/run2c_a_03_left_draft1.png" "$R/03_left.png"
cp "$R/raw/run2c_a_04_right_draft1.png" "$R/04_right.png"
python3 $S/outline_fit.py --masters $R --base $C/mm6_gua_rebuild_claude/references_hd --kind r --apply \
    --overlay $R/raw/outline_fit_overlay.png | grep -v "^    "
python3 $S/alpha_holes.py $R/0*.png | grep -v "^  "
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/xm1205/standing_views.png \
    --base $C/mm6_gua_rebuild_claude/references_hd --fit --title "tier A Soldier (round 1, fitted)" | grep -v "^  0"
sha256sum $R/0*.png
