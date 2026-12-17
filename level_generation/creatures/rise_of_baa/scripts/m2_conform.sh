#!/bin/bash
# Lane M2: conform all five masters of a beast tier to the base outline (conform_to_base.py: elastic warp, alpha =
# base alpha, gaps filled by texture copy), zero RGB under alpha 0, then the gate sheet with the fit row, holes and
# strays. Re-runs start from raw/preconform/ (conform_to_base.py), so they repeat exactly.
#     m2_conform.sh <family> <. | tier_c> <maestro set> "<title>" [extra conform_to_base.py args...]
set -u
FAM=$1
SUB=$2
SET=$3
TITLE=$4
shift 4
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$(python3 $S/m2_base.py "$FAM") || exit 2
R=$C/rob_${FAM}_claude/references_hd
[ "$SUB" != "." ] && R=$R/$SUB
V="00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png"
python3 $S/conform_to_base.py --masters $R --base $B --views $V "$@" | grep -v "^  " | tail -12
for v in $V; do
    python3 $S/zero_clear_rgb.py $R/$v > /dev/null
done
python3 $S/outline_fit.py --masters $R --base $B --kind r --overlay $R/raw/outline_fit_overlay.png | grep IoU
for v in $V; do
    python3 $S/m2_stray.py $B/$v $R/$v | sed "s|$R/||"
done
python3 $S/alpha_holes.py $R/0*.png | grep -v "^ " | sed "s|$R/||"
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$SET/standing_views.png --base $B --fit \
    --title "$TITLE" > /dev/null
echo "sheet $R/gate_sheet.png"
sha256sum $R/0*.png | sed "s|$R/||" | cut -c1-8,65-
