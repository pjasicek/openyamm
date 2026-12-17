#!/bin/bash
# Lane L1 batch 3: the PROP RUN of a V family (the new part alone, brief section "New parts"), one Codex job:
# 00 first, then 01 and 02 with the prop 00 as an extra input.
#     l1_v_prop.sh <family> <maestro set> <prop folder>
set -u
FAM=$1
SET=$2
PROP=$3
C=level_generation/creatures
R=$C/rob_${FAM}_claude/references_hd
P=$R/$PROP
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
mkdir -p /home/pjasicek/github/OpenYAMM/$P/raw
exec bash /home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts/l1_codex.sh rob_${FAM}_claude $PROP prop1 "Follow the brief in $R/CODEX_BRIEF.md exactly. This is the PROP RUN: the part described in its 'New parts' section, ALONE, without the body, transparent background, 1536 x 1024 landscape, the whole part inside the frame with at least 40 px margins, even neutral studio light. First generate $P/00_three_quarter.png (front-right three-quarter, the same camera turn as the body 00 in input 1); then $P/01_front.png and $P/02_back.png with your selected prop 00 as an extra input, the same part, size and spread. Mirror-symmetric pair; the small root plate at the centre where it meets the body. Input 1 is the tier's selected body 00 (Claude-gated: the colours and the scale of the body the part attaches to); input 2 is Maestro's $SET standing_views.png (transparent PNG, palette index 0 is background; views 0 front .. 4 back: the part's shape, spread and colours); input 3 his attack frames (the part in motion, shape only). Use your built-in image generation; at most one corrective regeneration per view. $KEEP Raw returns in $P/raw/ named prop1_*. Write $P/generation_runs.json and $P/selected_views_review.png, and stop." \
    $R/00_three_quarter.png $C/rise_of_baa/native/$SET/standing_views.png $C/rise_of_baa/native/$SET/attack_front.png
