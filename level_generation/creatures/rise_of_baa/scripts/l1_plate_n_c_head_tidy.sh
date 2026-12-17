#!/bin/bash
# Lane L1, 2026-12-11: move ImageMagick's stray frame files (<view>-0.png, <view>-1.png) out of tier C's head folder.
set -eu
H=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd/tier_c/head
mkdir -p $H/raw/magick_frames
for v in 01_front 02_back 03_left 04_right; do
    for k in 0 1; do
        if [ -f $H/$v-$k.png ]; then
            mv $H/$v-$k.png $H/raw/magick_frames/$v-$k.png
        fi
    done
done
ls $H
