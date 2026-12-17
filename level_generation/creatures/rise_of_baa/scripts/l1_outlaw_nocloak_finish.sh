#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 20): finish the Outlaw's no-cloak tier masters: conform all five views to L9's
# renders exactly (R: the master's alpha becomes the render's alpha; conform_to_base.py, sources kept in
# raw/preconform/), zero the RGB under alpha 0, holes, and the gate sheet (Maestro, the masters, the renders).
#     l1_outlaw_nocloak_finish.sh <a | b>
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
O=$C/rob_outlaw_claude/references_hd
B=$O/nocloak_base
case $1 in
    a) R=$O/nocloak_a; SET=xm1208; T="A Outlaw" ;;
    b) R=$O/nocloak_b; SET=xm1209; T="B Cutthroat" ;;
    *) echo "unknown tier $1"; exit 2 ;;
esac
V="00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png"
python3 $S/conform_to_base.py --masters $R --base $B --views $V 2>&1 | grep -v "^$" | sed 's|.*references_hd/||'
for v in $V; do
    python3 $S/zero_clear_rgb.py $R/$v | grep -v "^  " | sed 's|.*/||'
    python3 $S/alpha_holes.py $R/$v | head -3 | sed 's|.*/||'
done
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$SET/standing_views.png --base $B --fit \
    --title "rob_outlaw no-cloak tier $T ($SET), R on L9's renders" > /dev/null
echo "sheet $R/gate_sheet.png"
