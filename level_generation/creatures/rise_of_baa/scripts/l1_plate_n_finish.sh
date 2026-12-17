#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 19): finish one tier of rob_plate_woman_n after its RUN 2: zero the RGB under
# alpha 0, alpha holes, sizes, gate sheet (Maestro over the five masters; for B and C tier A's masters below).
#     l1_plate_n_finish.sh <. | tier_b | tier_c>
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
A=$C/rob_plate_woman_n_claude/references_hd
case $1 in
    .) SET=xm1055; R=$A; EXTRA=() ;;
    tier_b) SET=xm1056; R=$A/tier_b; EXTRA=(--base $A) ;;
    tier_c) SET=xm1057; R=$A/tier_c; EXTRA=(--base $A) ;;
    *) echo "unknown tier $1"; exit 2 ;;
esac
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    python3 $S/zero_clear_rgb.py $R/$v.png | grep -v "^  " | sed 's|.*/||'
    python3 $S/alpha_holes.py $R/$v.png | head -3 | sed 's|.*/||'
done
python3 $S/l1_sizes.py $R | sed 's|.*references_hd|references_hd|'
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$SET/standing_views.png "${EXTRA[@]}" \
    --title "rob_plate_woman_n $1 $SET (N, one body)" > /dev/null
echo "sheet $R/gate_sheet.png"
