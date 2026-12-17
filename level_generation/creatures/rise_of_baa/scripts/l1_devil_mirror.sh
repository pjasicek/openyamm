#!/bin/bash
# Lane L1, 2026-12-10, devil round 2: 04_right = the corrected 03_left mirrored (coordinator: no new generation;
# the body is symmetric: the necklace, the belt skull at the front and the edge-on front panel read the same
# mirrored, and the whip is a separate prop). Then alpha < 8 -> 0 on all five masters, and the gate sheet.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
D=$C/rob_devil_claude/references_hd
python3 $S/l1_mirror.py $D/03_left.png $D/04_right.png
python3 $S/l1_devil_whip_grade.py $D/00_three_quarter.png $D/01_front.png $D/02_back.png $D/03_left.png $D/04_right.png
python3 $S/alpha_holes.py $D/0*.png | grep -v "^  "
python3 $S/gate_sheet.py --masters $D --native $C/rise_of_baa/native/xm1023/standing_views.png \
    --title "rob_devil round 3: 03 corrected, 04 = 03 mirrored" > /dev/null
python3 $S/prop_sheet.py $D/prop_whip/gate_sheet.png --native $C/rise_of_baa/native/xm1023/attack_front.png \
    --masters $D/prop_whip/00_three_quarter.png $D/prop_whip/01_face.png $D/prop_whip/02_edge.png $D/prop_whip/03_strand.png \
    --h 600 > /dev/null
sha256sum $D/0*.png $D/prop_whip/0*.png | cut -c1-8 | paste -sd' '
