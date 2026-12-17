#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 19): the one corrective of tier C's 01_front and 02_back. RUN 2 kept tier A's
# scale mail on the chest and arms (and a maroon waist and thigh backs on 02), while the frozen 00 has an ornate silver
# cuirass and maroon leather upper sleeves. The RUN 2 selections move to tier_c/raw/selection_run2/.
set -u
C=level_generation/creatures
REPO=/home/pjasicek/github/OpenYAMM
A=$C/rob_plate_woman_n_claude/references_hd
R=$A/tier_c
N=$C/rise_of_baa/native/xm1057
L1=$REPO/$C/rise_of_baa/scripts/l1_codex.sh
mkdir -p $REPO/$R/raw/selection_run2
for v in 01_front 02_back; do
    cp $REPO/$R/$v.png $REPO/$R/raw/selection_run2/$v.png
done
exec bash $L1 rob_plate_woman_n_claude tier_c fix1 "Follow $R/TIER_BRIEF.md and $A/CODEX_BRIEF.md. CORRECTIVE (the only one) of tier C's 01_front.png and 02_back.png. Problem: your RUN 2 views (inputs 3 and 4, kept in raw/selection_run2/) kept tier A's SCALE MAIL on the chest and arms, and 02 also has a maroon waist band and maroon backs of the thighs; the frozen tier C 00 (input 5, the paint authority) has NO scale mail anywhere: an ornate polished SILVER cuirass covering the whole chest and belly with GOLD edges and gold flame engravings (from the back: a matching silver BACKPLATE with gold edges and a gold flame/V ornament, no scale), MAROON-brown leather upper sleeves (seen from the back too), silver-and-gold vambraces, the pale GOLD chain-mail skirt at the hips, silver cuisses with gold edges on the thighs (front AND back of the thighs silver plate, no maroon), gold knee cops, silver greaves. Regenerate $R/01_front.png as an EDIT of input 1 (tier A's 01_front.png) and $R/02_back.png as an EDIT of input 2 (tier A's 02_back.png): the same body, pose, limbs, hands, feet, canvas, scale and position as those inputs; tier C's head, spiked pauldrons, hip armour, straight sword and paint exactly as input 5, keeping from inputs 3 and 4 whatever already matches input 5 (helm, pauldrons, sword, legs below the knee). Maestro's sheet and attack frames are inputs 6 and 7 (transparent PNG, palette index 0 is background). One draft per view; pick the draft whose body matches its input 1 or 2 most closely. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Raw returns in $R/raw/ named fix1_*. Append to generation_runs.json (mark the RUN 2 selections superseded), rebuild $R/selected_views_review.png, and stop." \
    "$A/01_front.png" "$A/02_back.png" "$R/raw/selection_run2/01_front.png" "$R/raw/selection_run2/02_back.png" \
    "$R/00_three_quarter.png" "$N/standing_views.png" "$N/attack_front.png"
