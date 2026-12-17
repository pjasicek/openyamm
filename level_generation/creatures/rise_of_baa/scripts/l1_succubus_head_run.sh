#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 21, for L4): the Succubus's head masters, edits of the model's own head
# renders (head/base_views/, l1_succubus_head_render.py; the witch's cameras, horns removed). Brief by L4:
# rob_succubus_claude/references_hd/head/BRIEF.md.
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
B=$C/rob_succubus_claude/references_hd
V=$B/head/base_views
W=$C/rob_witch_claude/references_hd/head
exec bash $S/l1_codex.sh rob_succubus_claude head head_a "Follow the brief in $B/head/BRIEF.md exactly (its base views are made: $V/). Inputs, in order: 1-4 the base head views $V/01_front.png, $V/02_back.png, $V/03_left.png, $V/04_right.png (the images to edit for 01_front, 02_back, 03_left, 04_right: keep every outline pixel, repaint only); 5 $B/01_front.png and 6 $B/00_three_quarter.png (the accepted full-body masters: the face and hair authority); 7 $C/rise_of_baa/native/xm1222/standing_views.png (Maestro, identity only: black hair, pale skin, red lips); 8 $W/01_front.png (the witch's finished head front on the same mesh and outline: how the face and the hair veil were painted on it; NOT her colours or face). The HORNS are removed from the base views and have their own texture: keep the horn roots clear: the hair lies flat and smooth on top of the head where the horns rise (either side of the centre parting), no strands, ornaments, highlights or anything standing up from the crown. Make 01_front.png first, then the other three with it as the paint authority. Raw returns in $B/head/raw/ named head_a_*. Write $B/head/generation_runs.json and $B/head/selected_views_review.png, and stop." \
    $V/01_front.png $V/02_back.png $V/03_left.png $V/04_right.png $B/01_front.png $B/00_three_quarter.png \
    $C/rise_of_baa/native/xm1222/standing_views.png $W/01_front.png
