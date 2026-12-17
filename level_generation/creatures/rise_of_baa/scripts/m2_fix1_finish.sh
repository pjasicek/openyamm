#!/bin/bash
# Lane M2, 2026-12-12: finish the round-1 touch-ups of one tier folder: zero RGB under alpha 0, record the fix in
# generation_runs.json (alpha checked unchanged against raw/prefix1), rebuild the gate sheet, print the hashes.
#     m2_fix1_finish.sh <family> <. | tier_c> <maestro set> "<title>" "<what>" "<scripts>" [fix edit dir rel. or -]
#         [run label] [backup dir]   (defaults fix1, raw/prefix1; griffin C review round 2: r2 raw/prer2)
set -u
FAM=$1
SUB=$2
SET=$3
TITLE=$4
WHAT=$5
SCRIPTS=$6
EDIT=${7:--}
LABEL=${8:-fix1}
BACKUP=${9:-raw/prefix1}
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$(python3 $S/m2_base.py "$FAM") || exit 2
R=$C/rob_${FAM}_claude/references_hd
[ "$SUB" != "." ] && R=$R/$SUB
for v in 00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png; do
    python3 $S/zero_clear_rgb.py $R/$v > /dev/null
done
E=-
[ "$EDIT" != "-" ] && E=$R/$EDIT
python3 $S/m2_fix1_record.py $R "$WHAT" "$SCRIPTS" $E "$LABEL" "$BACKUP" || exit 3
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$SET/standing_views.png --base $B --fit \
    --title "$TITLE" > /dev/null
echo "sheet $R/gate_sheet.png"
sha256sum $R/0*.png | sed "s|$R/||" | cut -c1-8,65-
