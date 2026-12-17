#!/bin/bash
# Lane M1 (T2R, 2026-12-12): finish R tiers after RUN 2: l1_r_finish.py (zero RGB, outline fit under 0.95, measure),
# conform_to_base.py (alpha = base alpha; conform gaps reported), gate_sheet.py --fit.
#     m1_finish.sh <family> <project dir name> <base masters dir, relative to creatures/> <sub>:<set>:"<title>" ...
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
FAM=$1
PROJ=$2
BASE=$C/$3
shift 3
for spec in "$@"; do
    IFS=: read -r sub set title <<< "$spec"
    M=$C/$PROJ/references_hd
    [ "$sub" != "." ] && M=$M/$sub
    echo "=== $FAM $sub $set"
    [ -z "${SKIP_FINISH:-}" ] && python3 $S/l1_r_finish.py "$FAM" "$sub" "$set" --title "$title" 2>&1 | grep -i "iou\|fit\|hole\|error\|sheet" | head -20
    python3 $S/conform_to_base.py --masters "$M" --base "$BASE" \
        --views 00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png 2>&1 | tail -12
    python3 $S/gate_sheet.py --masters "$M" --native "$C/rise_of_baa/native/$set/standing_views.png" --base "$BASE" --fit \
        --title "$title (conformed)" 2>&1 | tail -2
    python3 $S/alpha_holes.py "$M"/0*.png 2>&1 | grep -v "holes>=50px 0" | tail -5
done
