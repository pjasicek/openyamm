#!/bin/bash
# Lane L1, 2026-12-11: the Executioner's scythe prop masters (rob_executioner_claude/references_hd/prop_scythe/, the
# brief's PROP RUN), one Codex job: 00 first, then 01 and 02 with the prop 00 as an extra input.
set -u
C=level_generation/creatures
R=$C/rob_executioner_claude/references_hd
P=$R/prop_scythe
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
mkdir -p /home/pjasicek/github/OpenYAMM/$P/raw
exec bash /home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts/l1_codex.sh rob_executioner_claude prop_scythe prop1 "Follow the brief in $R/CODEX_BRIEF.md exactly. This is the PROP RUN (the brief's 'PROP RUN (scythe ...)' item): the scythe ALONE, no hand, no body, nothing holding it, transparent background, 1254 x 1254 square, the WHOLE scythe inside the frame (the haft runs corner to corner if needed) with at least 60 px margins, near-orthographic camera, even neutral studio light, no floor, no shadow, no text. First generate $P/00_three_quarter.png (a three-quarter view of the scythe standing upright, blade at the top); then $P/01_face.png (flat side view, the blade's flat face to the camera, haft vertical) and $P/02_edge.png (edge view along the blade's plane, haft vertical) with your selected prop 00 as an extra input: the same scythe, proportions and materials. Input 1 is the selected body 00 of the Executioner (Claude-gated: the colours and scale of the figure that holds it; the haft is about 0.95 of that figure's height); input 2 is Maestro's xm1024 standing_views.png (transparent PNG, palette index 0 is background; views 0 front .. 4 back: the scythe beside the figure in every view); input 3 his attack frames (the scythe at every angle). Use your built-in image generation; at most one corrective regeneration per view. $KEEP Raw returns in $P/raw/ named prop1_*. Write $P/generation_runs.json and $P/selected_views_review.png, and stop." \
    $R/00_three_quarter.png $C/rise_of_baa/native/xm1024/standing_views.png $C/rise_of_baa/native/xm1024/attack_front.png
