#!/bin/bash
# Lane L1, 2026-12-10: one Codex region repaint per master folder (coordinator rule after review round 2): the gaps
# that conform_to_base.py could not fill by texture copy are marked magenta in raw/conform_gaps_<view>; Codex
# repaints only those areas, continuing the neighbouring paint, with Claude's hint per view. The results go to
# raw/region_edit/<view>; Claude composites them back with conform_to_base.py --from-edit (inside the mask only).
#
#     l1_region_edit.sh <project> <subdir|.> <label> <paint reference png> "<view>|<hint>" ...
set -u
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/level_generation/creatures/rise_of_baa/scripts
PROJECT=$1
SUB=$2
LABEL=$3
REF=$4
shift 4
T=level_generation/creatures/$PROJECT/references_hd
if [ "$SUB" != "." ]; then
    T=$T/$SUB
fi
mkdir -p $REPO/$T/raw/region_edit
inputs=()
list=""
n=0
for spec in "$@"; do
    view=${spec%%|*}
    hint=${spec#*|}
    n=$((n + 1))
    inputs+=("$T/raw/conform_gaps_$view")
    list="$list
- Input $n is $T/raw/conform_gaps_$view, to be written as $T/raw/region_edit/$view. What the magenta areas are: $hint"
done
n=$((n + 1))
MSG="You repaint marked regions of character reference images (front/back/side views of one figure on a transparent 1024x1536 canvas). In each marked input, some areas are painted solid MAGENTA (#FF00FF). Each magenta area is part of the figure whose paint is missing: the figure's outline there comes from the 3D model the paint will be projected onto, so the outline is right and only the paint is missing. For each marked input, EDIT it: repaint ONLY the magenta areas so they continue the paint next to them naturally (the same garment, material, pattern, shading and detail), as if the figure had been drawn filling that outline; fill every magenta pixel right up to the outer edge of the magenta area (it is the figure's outline); no magenta may remain, no background colour inside them, and no extra outline stroke along the old edge where the magenta begins. Do not change any non-magenta pixel; same canvas, scale and position. Input $n is the figure's three-quarter view, the paint reference for materials and colours.
$list
Use your built-in image generation, one edit per input, at most one corrective regeneration per input; pick the draft with no magenta left and the best continuation. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Write each selected result to its path above, raw returns as $T/raw/region_edit/raw_*, append a record to $T/generation_runs.json, and stop."
exec bash $S/l1_codex.sh "$PROJECT" "$SUB" "$LABEL" "$MSG" "${inputs[@]}" "$REF"
