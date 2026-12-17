#!/bin/bash
# Lane L1, 2026-12-11 (item 17): the Prophet's corrective head views. The first returns put his face lower and smaller
# than the base's golden mask, so the eyes, nose and mouth would project off the mask's relief. One corrective per
# view (01, 03, 04): the face painted exactly ON the mask's features. The first returns move to raw/preconform_r1/.
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/$C/rise_of_baa/scripts
H=$C/rob_prophet_claude/references_hd/head
HB=$C/rise_of_baa/work_l1/head_bases/mm7_m174_claude
mkdir -p $REPO/$H/raw/preconform_r1
for v in 01_front 03_left 04_right; do
    [ -f $REPO/$H/raw/preconform/$v.png ] && mv $REPO/$H/raw/preconform/$v.png $REPO/$H/raw/preconform_r1/$v.png
done
exec bash $S/l1_codex.sh rob_prophet_claude head head_a_fix "Corrective run (one per view) for the brief $H/BRIEF.md: regenerate ONLY 01_front.png, 03_left.png and 04_right.png in $H/. Problem with the first returns ($H/raw/preconform_r1/*.png): his face is painted lower and smaller than the golden face mask of the base view, so the eyes, nose and mouth would land off the mask's sculpted features on the 3D head. Fix: paint his face EXACTLY ON the mask: his eyes inside the mask's eye openings, his nose on the mask's nose, his mouth on the mask's mouth, his chin at the mask's chin, his brow and the gold laurel at the mask's upper edge; the mask's whole surface becomes his skin (no metal, no mask edge); his curly auburn hair on everything of the head outside the mask (the cap, the sides, the back hair). The sun rays: flat opaque mid-grey (they are cut off the mesh). Inputs, in order: 1 $HB/01_front.png, 2 $HB/03_left.png, 3 $HB/04_right.png (the images to edit, keep every outline pixel), 4 $H/02_back.png (the accepted back view: hair colour and curls), 5 $H/raw/preconform_r1/01_front.png (the first return: the face to keep, only moved and sized onto the mask), 6 $H/raw/input_front_head.png (the body master's head). Raw returns in $H/raw/ named head_a_fix_*. Update $H/generation_runs.json and $H/selected_views_review.png, and stop." \
    $HB/01_front.png $HB/03_left.png $HB/04_right.png $H/02_back.png $H/raw/preconform_r1/01_front.png $H/raw/input_front_head.png
