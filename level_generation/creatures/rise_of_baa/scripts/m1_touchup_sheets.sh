#!/bin/bash
# Lane M1 (2026-12-12): rebuild the body gate sheets of tiers whose masters m1_touchup.py edited (no finish, no conform:
# that would undo the touch-ups), and check the alpha is still the base's.
#     m1_touchup_sheets.sh <masters dir rel creatures/>:<base dir rel creatures/>:<set>:"<title>" ...
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
for spec in "$@"; do
    IFS=: read -r m base set title <<< "$spec"
    echo "=== $m"
    python3 $S/gate_sheet.py --masters "$C/$m" --native "$C/rise_of_baa/native/$set/standing_views.png" --base "$C/$base" \
        --fit --title "$title (conformed, touched up)" 2>&1 | tail -1
    python3 $S/alpha_holes.py "$C/$m"/0*.png 2>&1 | grep -v "holes>=50px 0" | tail -5
done
