#!/usr/bin/env bash
# Lane B3 (T2R): one tier's candidate shots against its accepted HD masters: review/t2r/vs_masters_<t>.png, masters
# (three-quarter, front, right, left) above the after shots (standing quarter, front, right; head quarter).
# Masters: references_hd/ for tier a, references_hd/tier_<t>/ otherwise. Usage: b3_vs_masters.sh <family> <tier>
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
f=$1; t=$2
P=$C/rob_${f}_claude
M=$P/references_hd
[ "$t" = a ] || M=$M/tier_$t
O=$P/review/t2r
python3 "$C/rise_of_baa/scripts/shots_sheet.py" "$O/vs_masters_$t.png" 4 360 \
    "$M/00_three_quarter.png" "$M/01_front.png" "$M/04_right.png" "$M/03_left.png" \
    "$O/after_${t}_standing_quarter.png" "$O/after_${t}_standing_front.png" "$O/after_${t}_standing_right.png" \
    "$O/after_${t}_head_quarter.png" | tail -1
