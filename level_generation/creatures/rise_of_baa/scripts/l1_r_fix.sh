#!/bin/bash
# Lane L1 batch 2: the one corrective regeneration (label run3) of an R tier's views that failed the outline gate.
#     l1_r_fix.sh <family> <. | tier_b | tier_c> <maestro set> "<tier name>" "<correction>" <view> ...
# Views like 01_front 02_back. Inputs: the base masters of those views (the images to edit), the tier's frozen 00
# (paint authority), the tier's current selections of those views (paint reference only) and Maestro's sheet.
set -u
FAM=$1
SUB=$2
SET=$3
TIER=$4
FIX=$5
shift 5
C=level_generation/creatures
B=$(python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_r_base.py "$FAM") || exit 2
R=$C/rob_${FAM}_claude/references_hd
[ "$SUB" != "." ] && R=$R/$SUB
BRIEF=$C/rob_${FAM}_claude/references_hd/CODEX_BRIEF.md
inputs=()
names=""
for v in "$@"; do
    inputs+=("$B/$v.png")
    names="$names $v.png"
done
n=${#inputs[@]}
inputs+=("$R/00_three_quarter.png")
for v in "$@"; do
    src=$R/raw/prefit/$v.png
    [ -f "/home/pjasicek/github/OpenYAMM/$src" ] || src=$R/$v.png
    inputs+=("$src")
done
inputs+=("$C/rise_of_baa/native/$SET/standing_views.png")
exec bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_codex.sh rob_${FAM}_claude "$SUB" run3 \
    "Follow the brief in $BRIEF. This is the ONE corrective regeneration (RUN 3) for $TIER ($SET), after Claude's outline gate failed for:$names (alpha IoU against the base master below 0.95 after a uniform fit). Regenerate ONLY those files in $R/, each an EDIT of the same-named base master (inputs 1-$n, in the order listed): keep EVERY outline pixel of the base master (same canvas, scale, position, pose); repaint only. Correction: $FIX Input $((n + 1)) is the tier's frozen 00_three_quarter.png (the paint authority); the next $n inputs are the current failed selections of the same views (their paint is right, their outline is not); the last input is Maestro's sheet (transparent PNG, palette index 0 is background). Use your built-in image generation, ONE draft per view; compare its alpha with the base master (alpha IoU) and record it. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Save raw returns in raw/ named run3_*, copy each to its final name even if its IoU is lower than the previous selection (Claude selects), append to generation_runs.json, and stop." \
    "${inputs[@]}"
