#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 18, for L4): the witch's head masters, edits of the model's own head renders
# (head/base_views/, l1_witch_head_render.py). Tier A first; tier B as a repaint of tier A's four views.
#     l1_witch_head_run.sh a|b
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
B=$C/rob_witch_claude/references_hd
V=$B/head/base_views
if [ "$1" = "a" ]; then
    exec bash $S/l1_codex.sh rob_witch_claude head head_a "Follow the brief in $B/head/BRIEF.md exactly, tier A, including its final Addendum (paint on the model's own head outline). Inputs, in order: 1-4 the base head views $V/01_front.png, $V/02_back.png, $V/03_left.png, $V/04_right.png (the images to edit for 01_front, 02_back, 03_left, 04_right: keep every outline pixel, repaint only); 5 $B/clean/01_front.png and 6 $B/clean/00_three_quarter.png (the face and hair authority); 7 $C/rise_of_baa/native/xm1220/standing_views.png (identity only). Make 01_front.png first, then the other three with it as the paint authority. Raw returns in $B/head/raw/ named head_a_*. Write $B/head/generation_runs.json and $B/head/selected_views_review.png, and stop." \
        $V/01_front.png $V/02_back.png $V/03_left.png $V/04_right.png $B/clean/01_front.png $B/clean/00_three_quarter.png \
        $C/rise_of_baa/native/xm1220/standing_views.png
fi
H=$B/head
exec bash $S/l1_codex.sh rob_witch_claude head/tier_b head_b "Follow the brief in $B/head/BRIEF.md exactly, tier B, including its final Addendum. Tier B is a repaint of tier A: inputs 1-4 are tier A's finished views $H/01_front.png, $H/02_back.png, $H/03_left.png, $H/04_right.png (edit each into the tier B view of the same name: same outline, same face; bright RED-ORANGE hair, purple-violet eye shadow, dark lips, no tiara); 5 $B/tier_b/clean/01_front.png and 6 $B/tier_b/clean/00_three_quarter.png (tier B's look); 7 $C/rise_of_baa/native/xm1221/standing_views.png (identity only). Raw returns in $H/tier_b/raw/ named head_b_*. Write $H/tier_b/generation_runs.json and $H/tier_b/selected_views_review.png, and stop." \
    $H/01_front.png $H/02_back.png $H/03_left.png $H/04_right.png $B/tier_b/clean/01_front.png \
    $B/tier_b/clean/00_three_quarter.png $C/rise_of_baa/native/xm1221/standing_views.png
