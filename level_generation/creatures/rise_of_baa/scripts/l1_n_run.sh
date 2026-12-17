#!/bin/bash
# Lane L1 batch 3: one Codex run of an N family's tier A masters (brief by l1_n_briefs.py).
#     l1_n_run.sh <family> <maestro set> <run1 | run2>
set -u
FAM=$1
SET=$2
RUN=$3
C=level_generation/creatures
R=$C/rob_${FAM}_claude/references_hd
N=$C/rise_of_baa/native/$SET
BRIEF=$R/CODEX_BRIEF.md
KEEP="Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha."
L1=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l1_codex.sh
if [ "$RUN" = "run1" ]; then
    exec bash $L1 rob_${FAM}_claude . run1 "Follow the brief in $BRIEF exactly. This is RUN 1: generate ONLY $R/00_three_quarter.png from input 1 (Maestro's standing views; transparent PNG, palette index 0 is background) and input 2 (his attack frames, details only). Use your built-in image generation; at most one corrective draft. $KEEP Raw returns in $R/raw/ named run1_*. Write $R/generation_runs.json, and stop." \
        "$N/standing_views.png" "$N/attack_front.png"
else
    exec bash $L1 rob_${FAM}_claude . run2 "Follow the brief in $BRIEF exactly. This is RUN 2: $R/00_three_quarter.png passed Claude's gate and is frozen (Claude only zeroed the colour under its transparent pixels). Generate $R/01_front.png, 02_back.png, 03_left.png and 04_right.png from input 1 (the selected 00: the same creature, pose, proportions and details), with inputs 2 and 3 (Maestro's standing views and attack frames). 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT. Use your built-in image generation; at most one corrective regeneration per view. $KEEP Raw returns in $R/raw/ named run2_*. Append to generation_runs.json, build $R/selected_views_review.png of the five selected views, and stop." \
        "$R/00_three_quarter.png" "$N/standing_views.png" "$N/attack_front.png"
fi
