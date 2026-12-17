#!/bin/bash
# Lane L1, 2026-12-10: glaive prop masters after RUN 2: background flattened to exactly #808080 on 01-04 (Codex
# left 1-6 level dust; originals in raw/preflatten/), then the gate sheet (Maestro's frames above, the masters below).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_soldier_claude/references_hd/prop_glaive
mkdir -p $P/raw/preflatten
for v in 01_profile_full 02_head_profile 03_head_edge 04_head_back; do
    [ -f $P/raw/preflatten/$v.png ] || cp $P/$v.png $P/raw/preflatten/$v.png
    python3 $S/l1_flat_bg_select.py $P/raw/preflatten/$v.png $P/$v.png \
        $(python3 -c "from PIL import Image; print(*Image.open('$P/raw/preflatten/$v.png').size)")
done
python3 $S/l1_glaive_sheet.py $P/gate_sheet.png $C/rob_soldier_claude/review/props/glaive_native_frames.png \
    $P/raw/native_head_crops.png $P/00_three_quarter.png $P/01_profile_full.png $P/02_head_profile.png \
    $P/03_head_edge.png $P/04_head_back.png
sha256sum $P/0*.png | sed "s|$P/||" | cut -c1-8,65-
