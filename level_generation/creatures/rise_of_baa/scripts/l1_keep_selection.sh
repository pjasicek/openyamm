#!/bin/bash
# Lane L1: keep a reviewed master selection under raw/<name>/ before a corrected run.
#
#     l1_keep_selection.sh <absolute references_hd dir> <name>
set -eu
D=$1
NAME=$2
mkdir -p "$D/raw/$NAME"
for f in 00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png gate_sheet.png selected_views_review.png generation_runs.json; do
    if [ -e "$D/$f" ]; then
        cp -p "$D/$f" "$D/raw/$NAME/$f"
    fi
done
sha256sum "$D/raw/$NAME"/*.png
