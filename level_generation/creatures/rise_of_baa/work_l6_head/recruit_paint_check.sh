#!/usr/bin/env bash
# Recompose the recruit's three head tiers and write raw | preview check images.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l6_head
for t in a b c; do
    bash $S/l6_head_paint.sh recruit $t meshy/retexture_head_${t}_v1 review_head 2>&1 | grep -E "skin \(" | cut -c1-200
    python3 $W/preview_pair.py recruit $t
done
