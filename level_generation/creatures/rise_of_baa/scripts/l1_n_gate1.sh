#!/bin/bash
# Lane L1 batch 3: RUN 1 look sheet of an N family (Maestro's standing views over the new 00), after the RGB clean.
#     l1_n_gate1.sh <family> <maestro set> [sub]
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_$1_claude/references_hd
[ $# -ge 3 ] && R=$R/$3
python3 $S/zero_clear_rgb.py $R/00_three_quarter.png | grep -v "^  "
python3 $S/alpha_holes.py $R/00_three_quarter.png | head -4
python3 $S/prop_sheet.py $R/raw/run1_gate.png --native $C/rise_of_baa/native/$2/standing_views.png \
    --masters $R/00_three_quarter.png --h 900 > /dev/null
echo "sheet $R/raw/run1_gate.png"
