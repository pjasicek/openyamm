#!/bin/bash
# Move ImageMagick's -0/-1 frame files out of the no-cloak tier folders.
set -e
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd
for T in nocloak_a nocloak_b; do
    mkdir -p "$R/$T/raw/magick_frames"
    for F in selected_views_review-0.png selected_views_review-1.png; do
        if [ -f "$R/$T/$F" ]; then
            mv "$R/$T/$F" "$R/$T/raw/magick_frames/$F"
        fi
    done
    ls "$R/$T"
done
