#!/bin/bash
# Lane M1 (2026-12-12): finish a family's head sets after Codex. Replaces calling l1_head15_finish.py directly:
#   1. m1_landmarks.py fix: register each 01_front to the base head's features (affine from edge matches, plus the
#      LOCAL feature moves), then l1_head15_finish.py conforms every view (registered fronts as placed);
#   2. m1_touchup.py --fresh: the family's head touch-ups in m1_touchups.json, on the new masters;
#   3. the head gate sheet again (HEAD_SHEET_ONLY), so it shows the touched masters;
#   4. the landmark check (eyes, nose, mouth against the base front; over 6 px fails).
#     m1_heads_finish.sh <family>
set -u
FAM=$1
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
python3 $S/m1_landmarks.py fix $FAM all 2>&1 | grep -E "affine|within|NOT|MISSING"
python3 $S/m1_touchup.py --fresh "rob_${FAM}_claude/references_hd/head/"
HEAD_SHEET_ONLY=1 python3 $S/l1_head15_finish.py $FAM | tail -1
python3 $S/m1_landmarks.py check $FAM
