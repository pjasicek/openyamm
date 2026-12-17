#!/bin/bash
# Lane L1, 2026-12-11 (coordinator, plate woman N review r1): targeted fixes of tier C, one run each.
#     l1_plate_n_c_review_fix.sh body   03_left and 04_right: the spiked pauldrons swept backward like wings; redraw
#                                       only the pauldrons as 00/01/02 show them (jutting sideways, end-on in profile)
#     l1_plate_n_c_review_fix.sh head   head/02_back: the steel strip between helmet rim and collar becomes brown neck
#                                       skin; softer white highlight on the dome in 02_back and 01_front
# The current views are kept in raw/pre_review/ first; Claude composites the returns back inside the fixed region.
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
A=$C/rob_plate_woman_n_claude/references_hd
R=$A/tier_c
L1=$REPO/$C/rise_of_baa/scripts/l1_codex.sh
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
if [ "$1" = "body" ]; then
    mkdir -p $REPO/$R/raw/pre_review
    for v in 03_left 04_right; do
        [ -f $REPO/$R/raw/pre_review/$v.png ] || cp $REPO/$R/$v.png $REPO/$R/raw/pre_review/$v.png
    done
    exec bash $L1 rob_plate_woman_n_claude tier_c review1 "Targeted fix of two tier C masters (brief $R/TIER_BRIEF.md and $A/CODEX_BRIEF.md). Reviewers found a hard fault: in 03_left (input 1) and 04_right (input 2) the large spiked silver-and-gold pauldrons sweep BACKWARD like wings, reaching about 160 px behind her back, while the three-quarter, front and back views (inputs 3, 4, 5) show the same pauldrons jutting SIDEWAYS from the shoulders. Fix: as EDITS of inputs 1 and 2, redraw ONLY the pauldrons: in a pure profile a pauldron that juts sideways is seen END-ON, so it is strongly foreshortened: a compact cluster of the gold-edged spiked plates sitting OVER the shoulder joint and the top of the upper arm, its points toward the camera (near side) or hidden behind the head and neck (far side), and NOTHING sticking out behind the back or in front of the chest beyond the shoulder's own depth (plus a few cm). Everything else in each view stays exactly as it is: helm, face, body, arms, sword, legs, colours, canvas, scale and position; the background where the backward wings were becomes transparent. Write $R/03_left.png and $R/04_right.png. Use your built-in image generation; one draft per view (a second only if the first still sweeps the plates back); pick the draft that changes the least outside the shoulders. $KEEP Raw returns in $R/raw/ named review1_*. Append to $R/generation_runs.json, rebuild $R/selected_views_review.png, and stop." \
        "$R/raw/pre_review/03_left.png" "$R/raw/pre_review/04_right.png" "$R/00_three_quarter.png" "$R/01_front.png" \
        "$R/02_back.png"
fi
H=$R/head
mkdir -p $REPO/$H/raw/pre_review
for v in 01_front 02_back; do
    [ -f $REPO/$H/raw/pre_review/$v.png ] || cp $REPO/$H/$v.png $REPO/$H/raw/pre_review/$v.png
done
exec bash $L1 rob_plate_woman_n_claude tier_c/head review1 "Targeted fix of two tier C head views (brief $H/BRIEF.md). 1) In 02_back (input 1) the strip between the helmet's lower rim and the gorget collar is painted as STEEL; the side views (inputs 3 and 4) show it is her bare NECK: repaint that strip as the same smooth dark-brown neck skin the side views show (soft shading, the nape under the helmet rim in shadow). 2) The white specular highlight on the helmet dome is too hot in 02_back and in 01_front (input 2): soften it to a gentle broad sheen on the same polished silver (no blown-out white spot), matching the side views' dome. Edit inputs 1 and 2 in place as EDITS: the same outline, canvas, scale and position; nothing else changes. Write $H/02_back.png and $H/01_front.png. Use your built-in image generation; one draft per view; pick the draft that changes least outside the fixed areas. $KEEP Raw returns in $H/raw/ named review1_*. Append to $H/generation_runs.json, rebuild $H/selected_views_review.png, and stop." \
    "$H/raw/pre_review/02_back.png" "$H/raw/pre_review/01_front.png" "$H/03_left.png" "$H/04_right.png"
