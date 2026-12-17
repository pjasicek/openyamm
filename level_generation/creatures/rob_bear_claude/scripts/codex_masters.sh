#!/bin/bash
# Lane L11: one Codex image-generation run of the bear's HD masters through the shared Codex slots.
#     codex_masters.sh run1 | run2 | fix <view file> "<correction>"
set -u
REPO=/home/pjasicek/github/OpenYAMM
P=level_generation/creatures/rob_bear_claude
R=$P/references_hd
BRIEF=$R/CODEX_BRIEF.md
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Do not resize."
L1=$REPO/level_generation/creatures/rise_of_baa/scripts/l1_codex.sh
case "$1" in
    run1)
        exec bash "$L1" rob_bear_claude . run1 "Follow the brief in $BRIEF exactly. This is RUN 1: generate ONLY $R/00_three_quarter.png from the brief's text (there are no input images). Use your built-in image generation; at most one corrective draft. $KEEP Raw returns in $R/raw/ named run1_*. Write $R/generation_runs.json, and stop."
        ;;
    run2)
        exec bash "$L1" rob_bear_claude . run2 "Follow the brief in $BRIEF exactly. This is RUN 2: $R/00_three_quarter.png passed Claude's gate and is frozen (Claude only zeroed the colour under its transparent pixels). Generate $R/01_front.png, 02_back.png, 03_left.png and 04_right.png from input 1 (the selected 00: the same bear, pose, proportions, colours and fur). 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT. Use your built-in image generation; at most one corrective regeneration per view. $KEEP Raw returns in $R/raw/ named run2_*. Append to generation_runs.json, build $R/selected_views_review.png of the five selected views, and stop." \
            "$R/00_three_quarter.png"
        ;;
    review2)
        # Reviewer round 1 failed 01 and 02 (reviews/r1-r3.md); 00, 03, 04 frozen. One draft each, 01 first.
        FIX01="01_front.png: the same bear and stance as input 1. EXACTLY FIVE toes and FIVE claws on EACH front paw (the previous draft had six) and five on each hind paw; the claws DARK black-brown, matte, not silver, grey or chrome. The hind paws only slightly outside the front paws (not far outboard). The lighter frosted fur tips scattered in irregular broken patches on the hump, neck and shoulders exactly as in input 1, NOT concentric rings or bands around the head or chest. Eyes small and DARK brown (not amber). Muzzle a little darker toward the black nose."
        FIX02="02_back.png: seen straight from BEHIND. From behind you see the BACKS of the legs: the hind paws show furry HEELS and the soles' rear pads with NO toes and NO claws facing the camera (the toes and claws point AWAY from the camera, hidden). The front paws, visible between the hind legs, likewise show their backs with no claws toward the camera. The rump is ONE ROUNDED MASS OF FUR with the short tail tuft at its top centre: NO cleft or crease down the middle of the rump. The body as broad as in the new 01_front: its width about 0.76 of its height (the previous draft was 0.64, too narrow); the hips and shoulders broad, the far shoulders visible beside the rump. The lighter frosted tips in irregular broken patches as in input 1, NOT horizontal bands or stripes across the rump. Dark black-brown claws wherever any show."
        SIZE="Keep 1536 x 1024, the bear about 790 px tall with all paws on the floor line at about y = 890 (the same scale and floor line as the other views), centred, true transparent background."
        exec bash "$L1" rob_bear_claude . review2 "Follow the brief in $BRIEF exactly. REVIEW ROUND 2: three reviewers failed $R/01_front.png and $R/02_back.png; 00, 03 and 04 are frozen (do not touch them). Input 1 is the frozen $R/00_three_quarter.png, the authority for the bear, its colours, fur and pose. Regenerate exactly ONE draft of each, 01 first, then 02 (02's width must match the new 01). Corrections: (1) $FIX01 (2) $FIX02 $SIZE $KEEP Before writing, move the previous files to $R/raw/round1_01_front.png and $R/raw/round1_02_back.png; save the raw returns in $R/raw/ named review2_*; write the new $R/01_front.png and $R/02_back.png; append to generation_runs.json; rebuild $R/selected_views_review.png; and stop." \
            "$R/00_three_quarter.png"
        ;;
    fix)
        VIEW=$2
        FIX=$3
        exec bash "$L1" rob_bear_claude . "fix_${VIEW%.png}" "Follow the brief in $BRIEF exactly. Regenerate ONLY $R/$VIEW (one draft) from input 1 (the selected 00: the same bear, pose, proportions, colours and fur) with this correction: $FIX $KEEP Keep the previous $VIEW as $R/raw/pre_fix_$VIEW, save the raw return in $R/raw/ named fix_*, write the new one as $R/$VIEW, append to generation_runs.json, rebuild $R/selected_views_review.png, and stop." \
            "$R/00_three_quarter.png"
        ;;
esac
