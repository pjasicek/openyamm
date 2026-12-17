#!/bin/bash
# Lane L1 batch 3: the one corrective regeneration (label run1c) of V tier 00 masters that failed Claude's run-1 read.
#     l1_v_fix_b3.sh eye_a | fallen_angel
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
case $1 in
eye_a)
    R=$C/rob_eye_claude/references_hd
    exec bash $S/l1_codex.sh rob_eye_claude . run1c "Follow the brief in $R/CODEX_BRIEF.md. This is the ONE corrective regeneration (RUN 1c) of tier A (Rotting Eye, xm1013) $R/00_three_quarter.png. The first selection redrew the creature from the front at another size and position; tier A must share tier C's mesh. Generate it as an EDIT of input 1 (tier C's selected 00, Claude-gated): keep the head's outline, size, position and three-quarter turn, the mouth, the central eye's place and EVERY tentacle's outline exactly; change only: (a) remove all six eyestalks: the head is plain brain-folded flesh where they stood (the head's outline without the stalks); (b) repaint in tier A's colours: pale PINKISH flesh, brain folds darker pink-brown, the central eye pale grey with a dark pupil, yellowed teeth, the tentacles pale pink flesh all the way to the tips (no violet, no yellow). Input 2 is the first tier A selection (its colours are right, its shape is not); input 3 is Maestro's xm1013 standing_views.png (transparent PNG, palette index 0 is background). Use your built-in image generation, at most one draft plus one correction; compare the alpha with input 1 minus the stalks. $KEEP Save raw returns in $R/raw/ named run1c_*, copy the selected one to $R/00_three_quarter.png (the first selection stays in raw/ as run1_draft*), append to generation_runs.json, and stop." \
        $R/tier_c/00_three_quarter.png $R/raw/run1_draft1.png $C/rise_of_baa/native/xm1013/standing_views.png
    ;;
eye_a2)
    # RUN 2 of tier A: edits of tier C's selected 01-04 (one mesh), stalks removed, tier A paint.
    R=$C/rob_eye_claude/references_hd
    exec bash $S/l1_codex.sh rob_eye_claude . run2 "Follow the brief in $R/CODEX_BRIEF.md. This is RUN 2 of tier A (Rotting Eye, xm1013): its 00_three_quarter.png passed Claude's gate and is frozen. Generate $R/01_front.png, 02_back.png, 03_left.png and 04_right.png, each an EDIT of tier C's same-named selected view (inputs 1-4 in the order 01, 02, 03, 04; tier A shares tier C's mesh): keep the head's outline, size and position, the mouth, the central eye's place and EVERY tentacle's outline exactly; change only: remove all six eyestalks (plain brain-folded flesh where they stood), and repaint with exactly the paint of input 5 (tier A's frozen 00: pale pinkish flesh, darker pink-brown folds, pale grey eye, pale pink tentacles to the tips). Input 6 is Maestro's xm1013 standing_views.png (transparent PNG, palette index 0 is background). 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT, as tier C's. Use your built-in image generation; at most one corrective regeneration per view. $KEEP Raw returns in $R/raw/ named run2_*. Append to generation_runs.json, build $R/selected_views_review.png of the five selected views, and stop." \
        $R/tier_c/01_front.png $R/tier_c/02_back.png $R/tier_c/03_left.png $R/tier_c/04_right.png $R/00_three_quarter.png $C/rise_of_baa/native/xm1013/standing_views.png
    ;;
fire_elemental)
    # RUN 2b: the image filter refused 01/03/04 of the bare figure (both attempts each). Add cooled-lava crust
    # plates over the chest and hips in 00 and 02 (edits), then 01/03/04 from the edited 00.
    R=$C/rob_fire_elemental_claude/references_hd
    mkdir -p /home/pjasicek/github/OpenYAMM/$R/raw/selection1
    cp /home/pjasicek/github/OpenYAMM/$R/00_three_quarter.png /home/pjasicek/github/OpenYAMM/$R/02_back.png /home/pjasicek/github/OpenYAMM/$R/raw/selection1/
    exec bash $S/l1_codex.sh rob_fire_elemental_claude . run2b "Follow the brief in $R/CODEX_BRIEF.md, with one change of design: the figure WEARS a fitted cover of thick cooled-lava CRUST plates (dark charred rock with the same thin glowing orange cracks): a rock-plate bodice covering the whole chest and upper back from the collarbones to the waist, and a rock-plate short skirt covering the hips and the buttocks to mid-thigh, close to the body like armour (no cloth). A non-sexual game elemental, like a stone statue. Steps: (1) $R/00_three_quarter.png as an EDIT of input 1 (the current 00): add only the crust bodice and skirt, keep everything else (pose, hair, face, arms, legs, canvas, scale, position) exactly. (2) $R/02_back.png as an EDIT of input 2 (the current back): the same crust bodice and skirt from behind, keep everything else exactly, and no semi-transparent halo around the figure (clean edges). (3) $R/01_front.png, $R/03_left.png (faces IMAGE LEFT) and $R/04_right.png (faces IMAGE RIGHT) from your edited 00: the same figure, pose, proportions, hair and crust cover. Input 3 is Maestro's xm1040 standing_views.png (transparent PNG, palette index 0 is background). Use your built-in image generation; at most one corrective regeneration per view. $KEEP Raw returns in $R/raw/ named run2b_*. Append to generation_runs.json (the first selections are kept in raw/selection1/, mark them superseded), rebuild $R/selected_views_review.png, and stop." \
        $R/raw/selection1/00_three_quarter.png $R/raw/selection1/02_back.png $C/rise_of_baa/native/xm1040/standing_views.png
    ;;
fallen_angel)
    R=$C/rob_fallen_angel_claude/references_hd
    mkdir -p /home/pjasicek/github/OpenYAMM/$R/raw/selection1
    cp /home/pjasicek/github/OpenYAMM/$R/00_three_quarter.png /home/pjasicek/github/OpenYAMM/$R/raw/selection1/00_three_quarter.png
    exec bash $S/l1_codex.sh rob_fallen_angel_claude . run1c "Follow the brief in $R/CODEX_BRIEF.md. This is the ONE corrective regeneration (RUN 1c) of $R/00_three_quarter.png. The first selection (input 2) has the right paint but was redrawn: the body turned to face the camera, moved right and the wings resized (alpha IoU 0.81 against the base). Generate it as an EDIT of input 1 (the base mm7_m150 00_three_quarter.png): keep the base's exact three-quarter turn of the body and head, its position, scale and pose, and EVERY outline pixel of both wings, the arms and the hands; change only: the helmet becomes long straight black hair to the shoulder blades, the kilt and legs become the long white robe to just above the ankles with bare feet below, and the paint of input 2 (white sleeveless linen robe with the royal-blue griffin shield on the chest, white cord belt, bare tanned arms, white-grey wings darker grey at the tips). Input 3 is Maestro's xm1001 standing_views.png (transparent PNG, palette index 0 is background). Use your built-in image generation, at most one draft plus one correction; compare the alpha with input 1 outside the head and legs. $KEEP Save raw returns in $R/raw/ named run1c_*, copy the selected one to $R/00_three_quarter.png, append to generation_runs.json, and stop." \
        $C/mm7_m150_claude/references_hd/00_three_quarter.png $R/raw/selection1/00_three_quarter.png $C/rise_of_baa/native/xm1001/standing_views.png
    ;;
water_spirit)
    # l1_v_fix_b3.sh water_spirit <. | tier_b | tier_c> <set> "<tier name>"
    R=$C/rob_water_spirit_claude/references_hd
    T=$R
    [ "$2" != "." ] && T=$R/$2
    mkdir -p /home/pjasicek/github/OpenYAMM/$T/raw/selection1
    cp /home/pjasicek/github/OpenYAMM/$T/00_three_quarter.png /home/pjasicek/github/OpenYAMM/$T/raw/selection1/00_three_quarter.png
    exec bash $S/l1_codex.sh rob_water_spirit_claude "$2" run1c "Follow the brief in $R/CODEX_BRIEF.md. This is the ONE corrective regeneration (RUN 1c) of $4 ($3) $T/00_three_quarter.png. The first selection (input 2) has the right paint and fins but was redrawn: the body moved right and grew, the tail got shorter, and the fluke is far too small (alpha IoU 0.77 against the base; all tiers and the base share one body). Generate it as an EDIT of input 1 (the base mm7_m282 00_three_quarter.png): keep the base's exact position, scale and pose, EVERY outline pixel of the torso, arms, hands and the whole tail curve up to where the rattle starts; change only: the snake hair becomes the bald fish head of the same size with this tier's head fins, the quiver is removed (plain back), and the rattle at the tail tip becomes a BROAD two-lobed fish FLUKE, each lobe about as long as the forearm, the whole fluke as wide as the hips; then the paint and fins of input 2. No nipples (smooth scaled skin plates on the chest). Input 3 is Maestro's $3 standing_views.png (transparent PNG, palette index 0 is background). Use your built-in image generation, at most one draft plus one correction; compare the alpha with input 1 outside the head, back and tail tip. $KEEP Save raw returns in $T/raw/ named run1c_*, copy the selected one to $T/00_three_quarter.png, append to generation_runs.json, and stop." \
        $C/mm7_m282_claude/references_hd/00_three_quarter.png $T/raw/selection1/00_three_quarter.png $C/rise_of_baa/native/$3/standing_views.png
    ;;
esac
