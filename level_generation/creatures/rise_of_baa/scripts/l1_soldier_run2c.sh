#!/bin/bash
# Lane L1: soldier review round 1 correction, RUN 2c for one tier (A: ".", B: "tier_b").
#     l1_soldier_run2c.sh <. | tier_b> <set xm1205|xm1206> <tier name>
set -u
SUB=$1
SET=$2
TIER=$3
C=level_generation/creatures
B=$C/mm6_gua_rebuild_claude/references_hd
if [ "$SUB" = "." ]; then
    R=$C/rob_soldier_claude/references_hd
else
    R=$C/rob_soldier_claude/references_hd/$SUB
fi
MSG="Follow the brief in level_generation/creatures/rob_soldier_claude/references_hd/CODEX_BRIEF.md exactly. This is RUN 2c of section 'Review round 1 correction' for $TIER ($SET): regenerate 01_front.png, 02_back.png, 03_left.png and 04_right.png into $R/, each one an EDIT of the same-named base master that keeps every outline pixel of it (body, arms, fists, legs, feet, helmet and hood exactly; repaint only), with the tier's paint. Attached images in order: 1 Maestro's $SET standing_views.png (transparent PNG, palette index 0 is background; view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back; in view 0 his right hand is on the IMAGE LEFT); 2-5 the base masters 01_front, 02_back, 03_left, 04_right (the image to edit for each view: keep every outline pixel; repaint only); 6-9 the tier's first-selection masters 01_front, 02_back, 03_left, 04_right (paint design only; their outlines are the fault); 10 the tier's frozen 00_three_quarter.png (paint authority). Paint inside the base outline: straight trouser legs inside the base legs, boot leather inside the base lower legs and shoes with no flared cuffs past them, a compact sash knot with no tail below the belt, pauldrons (tier B only) painted only on the base's shoulder caps, vest buttons as Maestro's. Before selecting, compare each draft's alpha mask with its base master (the gate needs IoU >= 0.95) and pick the closer draft; at most one corrective regeneration per view. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Raw returns in raw/ named run2c_*. Append the runs to generation_runs.json (first-selection records stay, marked superseded by review round 1), rebuild selected_views_review.png, and stop."
exec bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_codex.sh rob_soldier_claude "$SUB" run2c "$MSG" \
    "$C/rise_of_baa/native/$SET/standing_views.png" \
    "$B/01_front.png" "$B/02_back.png" "$B/03_left.png" "$B/04_right.png" \
    "$R/raw/selection1/01_front.png" "$R/raw/selection1/02_back.png" "$R/raw/selection1/03_left.png" \
    "$R/raw/selection1/04_right.png" "$R/00_three_quarter.png"
