#!/bin/bash
# Lane M1 (T2R, 2026-12-12): one tier's head-master Codex job (as l1_head17_run.sh), after m1_head_prep.py.
#     m1_head_run.sh <family> <sub|.> <set> <base head name>
set -u
FAM=$1
SUB=$2
SET=$3
BASE=$4
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
B=$C/rob_${FAM}_claude/references_hd
HB=$C/rise_of_baa/work_l1/head_bases/$BASE
if [ "$SUB" = "." ]; then H=$B/head; T=$B; HS=head; LAB=head_a; else H=$B/head/$SUB; T=$B/$SUB; HS=head/$SUB; LAB=head_${SUB#tier_}; fi
exec bash $S/l1_codex.sh rob_${FAM}_claude "$HS" $LAB "Follow the brief in $H/BRIEF.md exactly. Inputs, in order: 1-4 the base head views $HB/01_front.png, $HB/02_back.png, $HB/03_left.png, $HB/04_right.png (the images to edit for 01_front, 02_back, 03_left, 04_right: keep every outline pixel and every facial feature position, repaint only); 5 the tier's body master $T/01_front.png and 6 $H/raw/input_front_head.png (Claude's 3x crop of its head on grey: the paint authority for the face and head); 7 Maestro's $C/rise_of_baa/native/$SET/standing_views.png (transparent PNG; identity only). Make 01_front.png first, then the other three with it as the paint authority. Raw returns in $H/raw/ named ${LAB}_*. Write $H/generation_runs.json and $H/selected_views_review.png, and stop." \
    $HB/01_front.png $HB/02_back.png $HB/03_left.png $HB/04_right.png $T/01_front.png $H/raw/input_front_head.png \
    $C/rise_of_baa/native/$SET/standing_views.png
