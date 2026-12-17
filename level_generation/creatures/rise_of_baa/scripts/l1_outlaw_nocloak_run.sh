#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 20): Codex runs of the Outlaw's no-cloak tier A and B masters, R retextures
# of L9's renders in rob_outlaw_claude/references_hd/nocloak_base/ (brief NOCLOAK_BRIEF.md).
#     l1_outlaw_nocloak_run.sh <a | b> <run1 | run2>
set -u
C=level_generation/creatures
O=$C/rob_outlaw_claude/references_hd
B=$O/nocloak_base
BRIEF=$O/NOCLOAK_BRIEF.md
L1=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts/l1_codex.sh
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
case $1 in
    a) SUB=nocloak_a; SET=xm1208; NAME="tier A, Outlaw"; OLD=$O/00_three_quarter.png ;;
    b) SUB=nocloak_b; SET=xm1209; NAME="tier B, Cutthroat"; OLD=$O/tier_b/00_three_quarter.png ;;
    *) echo "unknown tier $1"; exit 2 ;;
esac
R=$O/$SUB
N=$C/rise_of_baa/native/$SET/standing_views.png
if [ "$2" = "run1" ]; then
    exec bash $L1 rob_outlaw_claude $SUB run1 "Follow the brief in $BRIEF exactly. This is RUN 1 for $NAME ($SET): generate ONLY $R/00_three_quarter.png as an EDIT of input 1, the no-cloak base render 00_three_quarter.png: keep every outline pixel (hood, shoulders, arms, hands, vest, belt, hem, legs, boots), same canvas, scale and position; repaint only, with this tier's outfit from the brief's mapping and Maestro's sheet (input 2: transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back; in view 0 the figure's right hand is on the IMAGE LEFT). Input 3 is the tier's earlier cloaked master: keep its hood, mask, eyes, vest front, belt, leggings and boots paint, but draw NO cloak. The arms and every bit of skin are the face's warm tanned tone. Use your built-in image generation; at most one corrective draft; before selecting compare the draft's alpha with input 1 (alpha IoU) and pick the closer draft that has the tier's paint. $KEEP Raw returns in $R/raw/ named run1_*. Write $R/generation_runs.json, and stop." \
        "$B/00_three_quarter.png" "$N" "$OLD"
fi
exec bash $L1 rob_outlaw_claude $SUB run2 "Follow the brief in $BRIEF exactly. This is RUN 2 for $NAME ($SET): the tier's $R/00_three_quarter.png passed Claude's gate and is frozen. Generate $R/01_front.png, 02_back.png, 03_left.png and 04_right.png, each an EDIT of the same-named no-cloak base render (inputs 1-4 in the order 01, 02, 03, 04): keep every outline pixel, same canvas, scale and position; repaint only, with exactly the paint of input 5 (the selected tier 00). Input 6 is Maestro's sheet (transparent PNG, palette index 0 is background; views 0 front .. 4 back): paint the back, the shoulders and the upper arms from its views 3 and 4. The arms and every bit of skin are the face's warm tanned tone. 01: the figure's right hand on the IMAGE LEFT; 03 faces IMAGE LEFT; 04 faces IMAGE RIGHT, as the base renders. Use your built-in image generation; at most one corrective regeneration per view; before selecting compare each draft's alpha with its base render (alpha IoU) and pick the closer draft that has the tier's paint. $KEEP Raw returns in $R/raw/ named run2_*. Append to $R/generation_runs.json, build $R/selected_views_review.png of the five selected views, and stop." \
    "$B/01_front.png" "$B/02_back.png" "$B/03_left.png" "$B/04_right.png" "$R/00_three_quarter.png" "$N"
