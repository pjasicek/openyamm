#!/bin/bash
# Lane L1, 2026-12-11 (plate woman N head_v8): one Codex run per tier, painting the four head views over the v7 model's
# renders (references_hd/head_v8/BRIEF.md).
#     l1_plate_n_v8_run.sh a|b|c [extra instruction]
set -u
t=$1
EXTRA=${2:-}
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
B=$C/rob_plate_woman_n_claude/references_hd
V=$B/head_v8/$t/base_views
case $t in
    a) OLD=$B/head; X=xm1055 ;;
    b) OLD=$B/tier_b/head; X=xm1056 ;;
    c) OLD=$B/tier_c/head; X=xm1057 ;;
esac
exec bash $S/l1_codex.sh rob_plate_woman_n_claude head_v8/$t v8_$t "Follow the brief in $B/head_v8/BRIEF.md exactly, tier ${t^^}. Inputs, in order: 1-4 the images to edit $V/grey_01_front.png, $V/grey_02_back.png, $V/grey_03_left.png, $V/grey_04_right.png (deliverables 01_front.png, 02_back.png, 03_left.png, 04_right.png: keep every outline pixel and feature position, repaint the surfaces only, flat grey 128 background); 5 $OLD/01_front.png and 6 $OLD/03_left.png (the look authority, not the framing); 7 $C/rise_of_baa/native/$X/standing_views.png (identity only). Make 01_front.png first, then the other three with it as an extra input. Write into $B/head_v8/$t/ only, raw returns in $B/head_v8/$t/raw/. Write generation_runs.json and selected_views_review.png there, and stop. $EXTRA" \
    $V/grey_01_front.png $V/grey_02_back.png $V/grey_03_left.png $V/grey_04_right.png $OLD/01_front.png \
    $OLD/03_left.png $C/rise_of_baa/native/$X/standing_views.png
