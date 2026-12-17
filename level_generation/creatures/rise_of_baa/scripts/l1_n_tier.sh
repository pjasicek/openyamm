#!/bin/bash
# Lane L1 batch 3: a later tier of an N family as an EDIT of tier A's selected masters (brief: <sub>/TIER_BRIEF.md).
#     l1_n_tier.sh <family> <tier_b | tier_c> <maestro set> <run1 | run2>
set -u
FAM=$1
SUB=$2
SET=$3
RUN=$4
C=level_generation/creatures
A=$C/rob_${FAM}_claude/references_hd
R=$A/$SUB
N=$C/rise_of_baa/native/$SET/standing_views.png
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
L1=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts/l1_codex.sh
if [ "$RUN" = "run1c" ]; then
    # The one corrective of 00: RUN 1 moved the legs. Input 1 is tier A's 00 (the geometry), input 2 the RUN 1
    # selection (the paint, kept in raw/selection1/).
    mkdir -p /home/pjasicek/github/OpenYAMM/$R/raw/selection1
    cp /home/pjasicek/github/OpenYAMM/$R/00_three_quarter.png /home/pjasicek/github/OpenYAMM/$R/raw/selection1/
    exec bash $L1 rob_${FAM}_claude "$SUB" run1c "Follow $R/TIER_BRIEF.md and $A/CODEX_BRIEF.md. CORRECTIVE of RUN 1 (the only one): your RUN 1 image (input 2) has the right paint but REDREW the legs in other places. Generate $R/00_three_quarter.png again as a pixel-exact EDIT of input 1 (tier A's 00): every leg, every joint, the body, the fangs stay exactly where they are in input 1, the same thickness, same canvas and position; ONLY the colours and surface change, to match input 2's paint. Nothing may be added outside input 1's outline. Use your built-in image generation; one draft (two at most); pick the draft whose alpha is closest to input 1. $KEEP Raw returns in $R/raw/ named run1c_*. Append to generation_runs.json (the RUN 1 selection is kept in raw/selection1/, mark it superseded), and stop." \
        "$A/00_three_quarter.png" "$R/raw/selection1/00_three_quarter.png"
elif [ "$RUN" = "run1" ]; then
    exec bash $L1 rob_${FAM}_claude "$SUB" run1 "Follow $R/TIER_BRIEF.md and $A/CODEX_BRIEF.md. This is RUN 1 of this tier: generate ONLY $R/00_three_quarter.png as an EDIT of input 1 (tier A's selected 00_three_quarter.png): keep every outline pixel, same canvas, scale, position and pose; repaint only, with the tier's paint from TIER_BRIEF.md and Maestro's sheet (input 2: transparent PNG, palette index 0 is background; views 0 front .. 4 back). Use your built-in image generation; at most one corrective draft; pick the draft whose alpha is closest to input 1. $KEEP Raw returns in $R/raw/ named run1_*. Write $R/generation_runs.json, and stop." \
        "$A/00_three_quarter.png" "$N"
else
    exec bash $L1 rob_${FAM}_claude "$SUB" run2 "Follow $R/TIER_BRIEF.md and $A/CODEX_BRIEF.md. This is RUN 2 of this tier: its 00_three_quarter.png passed Claude's gate and is frozen. Generate $R/01_front.png, 02_back.png, 03_left.png and 04_right.png, each an EDIT of tier A's same-named selected master (inputs 1-4 in the order 01, 02, 03, 04): keep every outline pixel, same canvas, scale, position; repaint only, with exactly the paint of input 5 (this tier's frozen 00). Input 6 is Maestro's sheet (transparent PNG, palette index 0 is background). 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT, as tier A's. Use your built-in image generation; at most one corrective regeneration per view; pick the draft whose alpha is closest to its input. $KEEP Raw returns in $R/raw/ named run2_*. Append to generation_runs.json, build $R/selected_views_review.png of the five views, and stop." \
        "$A/01_front.png" "$A/02_back.png" "$A/03_left.png" "$A/04_right.png" "$R/00_three_quarter.png" "$N"
fi
