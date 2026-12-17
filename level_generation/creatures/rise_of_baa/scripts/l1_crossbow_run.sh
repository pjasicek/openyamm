#!/bin/bash
# Lane L1, 2026-12-11: the Crossbowman's crossbow prop masters (rob_crossbowman_claude/references_hd/prop_crossbow/
# BRIEF.md). RUN 1 = 00 only from Maestro's frames; RUN 2 = 01-04 with the selected 00 as input 1.
#     l1_crossbow_run.sh run1 | run2 [extra instruction]
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
P=$C/rob_crossbowman_claude/references_hd/prop_crossbow
N=$C/rise_of_baa/native
EXTRA=${2:-}
NOTE="Inputs 2-4 are Maestro's small transparent PNG frames (palette index 0 is background) of the crossbowman: views 0 front .. 4 back, and the attack. Input 1 is an enlarged, labelled sheet of the crossbow in those frames."
KEEP="Write the selected results into $P exactly under the file names of the brief, raw returns in $P/raw/ named <run>_*, a record in $P/generation_runs.json and $P/selected_views_review.png, and stop."
if [ "$1" = "run1" ]; then
    exec bash $S/l1_codex.sh rob_crossbowman_claude prop_crossbow run1 "Follow the brief in $P/BRIEF.md exactly. This is RUN 1: generate ONLY $P/00_three_quarter.png (the whole crossbow alone, three-quarter from above-front-right, butt lower left, prod upper right, plain flat #808080 background, no shadow, no hands, no figure). $NOTE Read the shape off the frames: a warm brown wooden stock, a broad flat very dark prod with pale nocks and brass ferrules, an iron stirrup on the nose, a long thin trigger lever under the stock, a tan string cocked to the nut, no bolt. Use your built-in image generation; at most one corrective draft; pick the draft truest to the frames. $KEEP $EXTRA" \
        "$P/raw/native_crossbow_frames.png" "$N/xm1004/standing_views.png" "$N/xm1004/attack_front.png" \
        "$N/xm1006/standing_views.png"
else
    exec bash $S/l1_codex.sh rob_crossbowman_claude prop_crossbow run2 "Follow the brief in $P/BRIEF.md exactly. This is RUN 2: the selected $P/00_three_quarter.png (input 1) passed Claude's gate and is frozen: it is the shape and paint authority. Generate $P/01_top.png, 02_bottom.png, 03_left_side.png and 04_right_side.png as the brief's table says: the same crossbow, orthographic look, plain flat #808080 background, no shadow; butt LEFT and nose RIGHT in 01, 02 and 03, butt RIGHT in 04; 01 and 02 share one outline, 03 and 04 share one outline. Make 01_top first and use it with input 1 for the others. Input 2 is the enlarged native frames sheet, for checking. Use your built-in image generation; at most one corrective regeneration per view; before selecting, compare the outlines. $KEEP $EXTRA" \
        "$P/00_three_quarter.png" "$P/raw/native_crossbow_frames.png"
fi
