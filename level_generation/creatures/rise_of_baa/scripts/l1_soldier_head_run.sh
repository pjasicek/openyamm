#!/bin/bash
# Lane L1, 2026-12-11 (coordinator): the Soldier's per-tier head masters, edits of the mm6_gua head views.
#     l1_soldier_head_run.sh <. | tier_b | tier_c> <maestro set>
set -u
SUB=$1
SET=$2
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_head
B=$C/rob_soldier_claude/references_hd
if [ "$SUB" = "." ]; then H=$B/head; T=$B; LAB=head_a; else H=$B/head/$SUB; T=$B/$SUB; LAB=head_${SUB#tier_}; fi
mkdir -p $REPO/$H/raw
python3 $S/l1_crop.py $REPO/$H/raw/input_front_head.png 380 60 650 330 3.0 $REPO/$T/01_front.png > /dev/null
HS=head
[ "$SUB" != "." ] && HS=head/$SUB
exec bash $S/l1_codex.sh rob_soldier_claude "$HS" $LAB "Follow the brief in $B/head/BRIEF.md exactly, for tier folder $H (the tier row of the brief's table for $SET). Inputs, in order: 1-4 the base head views $G/00_front.png, $G/03_back.png, $G/02_left.png, $G/04_right.png (the images to edit for 01_front, 02_back, 03_left, 04_right: keep every outline pixel, repaint only); 5 the tier's body master $T/01_front.png and 6 $H/raw/input_front_head.png (Claude's 3x crop of its head on grey: the paint authority for the head); 7 Maestro's $C/rise_of_baa/native/$SET/standing_views.png (transparent PNG, palette index 0 is background; identity and colours only). Make 01_front.png first, then the other three with it as the paint authority. Raw returns in $H/raw/ named ${LAB}_*. Write $H/generation_runs.json and $H/selected_views_review.png, and stop." \
    $G/00_front.png $G/03_back.png $G/02_left.png $G/04_right.png $T/01_front.png $H/raw/input_front_head.png \
    $C/rise_of_baa/native/$SET/standing_views.png
