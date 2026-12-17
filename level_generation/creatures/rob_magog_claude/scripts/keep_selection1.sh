#!/bin/bash
# Keep the first selection (failed review round 1, 2026-12-10) under raw/selection1/ before the corrected run.
set -eu
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd
mkdir -p "$D/raw/selection1"
for f in 00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png gate_sheet.png selected_views_review.png generation_runs.json; do
    cp -p "$D/$f" "$D/raw/selection1/$f"
done
sha256sum "$D"/raw/selection1/*.png
