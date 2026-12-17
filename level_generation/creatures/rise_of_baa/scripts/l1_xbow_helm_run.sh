#!/bin/bash
# Lane L1, 2026-12-11 (crossbowman helmet paint masters, item 4): one Codex run per render folder
# (references_hd/helmets/BRIEF.md).
#     l1_xbow_helm_run.sh a_head|b_head|c_head|c_bust [extra instruction]
set -u
f=$1
EXTRA=${2:-}
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
B=$C/rob_crossbowman_claude/references_hd/helmets
V=$B/$f/base_views
case $f in
    a_head) X=xm1004 ;;
    b_head) X=xm1005 ;;
    *) X=xm1006 ;;
esac
exec bash $S/l1_codex.sh rob_crossbowman_claude helmets/$f helm_$f "Follow the brief in $B/BRIEF.md exactly, folder $f. Inputs, in order: 1-5 the images to edit $V/grey_00_three_quarter.png, $V/grey_01_front.png, $V/grey_02_back.png, $V/grey_03_left.png, $V/grey_04_right.png (deliverables 00_three_quarter.png, 01_front.png, 02_back.png, 03_left.png, 04_right.png: repaint ONLY the grey helmet shells (and in c_bust the grey shoulder plates), keep every outline and edge pixel, everything else as rendered, flat grey 128 background); 6 $B/maestro_${X}_heads.png (Maestro's helmet, look authority); 7 $C/rise_of_baa/native/$X/standing_views.png (identity only). Make 01_front.png first, then the others with it as an extra input. Write into $B/$f/ only, raw returns in $B/$f/raw/. Write generation_runs.json and selected_views_review.png there, and stop. $EXTRA" \
    $V/grey_00_three_quarter.png $V/grey_01_front.png $V/grey_02_back.png $V/grey_03_left.png $V/grey_04_right.png \
    $B/maestro_${X}_heads.png $C/rise_of_baa/native/$X/standing_views.png
