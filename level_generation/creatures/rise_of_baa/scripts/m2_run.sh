#!/bin/bash
# Lane M2 (T2R masters): one Codex run of a beast family tier, through l1_codex.sh (the shared Codex slots).
#     m2_run.sh <family> <. | tier_c> <maestro set> <run1 | run2> "<tier name>"
set -u
FAM=$1
SUB=$2
SET=$3
RUN=$4
TIER=$5
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
B=$(python3 $S/m2_base.py "$FAM") || exit 2
R=$C/rob_${FAM}_claude/references_hd
if [ "$SUB" != "." ]; then
    R=$R/$SUB
fi
N=$C/rise_of_baa/native/$SET/standing_views.png
BRIEF=$C/rob_${FAM}_claude/references_hd/CODEX_BRIEF.md
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
FACE="Input 2 is Maestro's sheet (transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back): colours, patterns and materials only, not shape."
if [ "$RUN" = "run1" ]; then
    exec bash $S/l1_codex.sh rob_${FAM}_claude "$SUB" run1 "Follow the brief in $BRIEF exactly. This is RUN 1 for $TIER ($SET): generate ONLY $R/00_three_quarter.png as an EDIT of input 1, the base 00_three_quarter.png: keep every outline pixel (head, ears, horns, wings and wing tips, legs, toes, claws, tail), same canvas, scale and position; repaint only, with this tier's mapping from the brief. $FACE Use your built-in image generation; at most one corrective draft; before selecting compare the draft's alpha with input 1 (alpha IoU) and pick the closer draft that has the tier's paint. $KEEP Raw returns in raw/ named run1_*. Write generation_runs.json in the tier folder, and stop." \
        "$B/00_three_quarter.png" "$N"
else
    exec bash $S/l1_codex.sh rob_${FAM}_claude "$SUB" run2 "Follow the brief in $BRIEF exactly. This is RUN 2 for $TIER ($SET): the tier's 00_three_quarter.png passed Claude's gate and is frozen (Claude only zeroed the colour under its transparent pixels). Generate $R/01_front.png, 02_back.png, 03_left.png and 04_right.png, each an EDIT of the same-named base master (inputs 1-4 in the order 01, 02, 03, 04): keep every outline pixel, same canvas, scale and position, and the same facing as that base master; repaint only, with exactly the paint of input 5 (the selected tier 00). Input 6 is Maestro's sheet (transparent PNG, palette index 0 is background; views 0 front .. 4 back): colours, patterns and materials only. Use your built-in image generation; at most one corrective regeneration per view; before selecting compare each draft's alpha with its base master (alpha IoU; Claude's gate needs >= 0.95) and pick the closer draft that has the tier's paint. $KEEP Raw returns in raw/ named run2_*. Append to generation_runs.json, build selected_views_review.png of the five selected views, and stop." \
        "$B/01_front.png" "$B/02_back.png" "$B/03_left.png" "$B/04_right.png" "$R/00_three_quarter.png" "$N"
fi
