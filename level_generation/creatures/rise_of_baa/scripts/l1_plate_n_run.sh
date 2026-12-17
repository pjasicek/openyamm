#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 19): Codex runs for the plate-armoured woman's new-model masters
# (rob_plate_woman_n_claude; briefs by l1_plate_n_briefs.py).
#     l1_plate_n_run.sh a run1 | a run2       tier A, new from Maestro's xm1055 frames
#     l1_plate_n_run.sh tier_b run1 | run2    tier B (xm1056) as an edit of tier A's selected masters
#     l1_plate_n_run.sh tier_c run1 | run2    tier C (xm1057), likewise
set -u
C=level_generation/creatures
A=$C/rob_plate_woman_n_claude/references_hd
L1=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts/l1_codex.sh
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
TIER=$1
RUN=$2
if [ "$TIER" = "a" ]; then
    N=$C/rise_of_baa/native/xm1055
    if [ "$RUN" = "run1" ]; then
        exec bash $L1 rob_plate_woman_n_claude . run1 "Follow the brief in $A/CODEX_BRIEF.md exactly. This is RUN 1: generate ONLY $A/00_three_quarter.png from input 1 (Maestro's standing views; transparent PNG, palette index 0 is background) and input 2 (her attack frames: face, helmet, armour and the curved sword's shape and grip). Use your built-in image generation; at most one corrective draft. $KEEP Raw returns in $A/raw/ named run1_*. Write $A/generation_runs.json, and stop." \
            "$N/standing_views.png" "$N/attack_front.png"
    fi
    exec bash $L1 rob_plate_woman_n_claude . run2 "Follow the brief in $A/CODEX_BRIEF.md exactly. This is RUN 2: $A/00_three_quarter.png passed Claude's gate and is frozen (Claude only zeroed the colour under its transparent pixels). Generate $A/01_front.png, 02_back.png, 03_left.png and 04_right.png from input 1 (the selected 00: the same woman, armour, sword, pose, proportions and details), with inputs 2 and 3 (Maestro's standing views and attack frames). The sword stays in her RIGHT hand with the same blade angle: in 01_front on the IMAGE LEFT, in 02_back on the IMAGE RIGHT. 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT. Use your built-in image generation; at most one corrective regeneration per view. $KEEP Raw returns in $A/raw/ named run2_*. Append to generation_runs.json, build $A/selected_views_review.png of the five selected views, and stop." \
        "$A/00_three_quarter.png" "$N/standing_views.png" "$N/attack_front.png"
fi
case $TIER in
    tier_b) SET=xm1056 ;;
    tier_c) SET=xm1057 ;;
    *) echo "unknown tier $TIER"; exit 2 ;;
esac
R=$A/$TIER
N=$C/rise_of_baa/native/$SET
if [ "$RUN" = "run1" ]; then
    exec bash $L1 rob_plate_woman_n_claude "$TIER" run1 "Follow $R/TIER_BRIEF.md and $A/CODEX_BRIEF.md. This is RUN 1 of this tier: generate ONLY $R/00_three_quarter.png as an EDIT of input 1 (tier A's selected 00_three_quarter.png): the same body, pose, limbs, hands, feet, canvas, scale and position; change only the head (helmet or hair), the pauldrons, the hip armour, the sword and the paint, as TIER_BRIEF.md says, from Maestro's sheet (input 2: transparent PNG, palette index 0 is background; views 0 front .. 4 back) and attack frames (input 3: details and the sword). Use your built-in image generation; at most one corrective draft; pick the draft whose body (arms, legs, torso, feet) matches input 1 most closely. $KEEP Raw returns in $R/raw/ named run1_*. Write $R/generation_runs.json, and stop." \
        "$A/00_three_quarter.png" "$N/standing_views.png" "$N/attack_front.png"
fi
exec bash $L1 rob_plate_woman_n_claude "$TIER" run2 "Follow $R/TIER_BRIEF.md and $A/CODEX_BRIEF.md. This is RUN 2 of this tier: its 00_three_quarter.png passed Claude's gate and is frozen. Generate $R/01_front.png, 02_back.png, 03_left.png and 04_right.png, each an EDIT of tier A's same-named selected master (inputs 1-4 in the order 01, 02, 03, 04): the same body, pose, limbs, hands, feet, canvas, scale and position; change only the head, pauldrons, hip armour, sword and paint, exactly as in input 5 (this tier's frozen 00). Inputs 6 and 7 are Maestro's sheet and attack frames (transparent PNG, palette index 0 is background). 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT, as tier A's. Use your built-in image generation; at most one corrective regeneration per view; pick the draft whose body matches its input most closely. $KEEP Raw returns in $R/raw/ named run2_*. Append to generation_runs.json, build $R/selected_views_review.png of the five views, and stop." \
    "$A/01_front.png" "$A/02_back.png" "$A/03_left.png" "$A/04_right.png" "$R/00_three_quarter.png" \
    "$N/standing_views.png" "$N/attack_front.png"
