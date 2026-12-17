#!/bin/bash
# Lane L1, 2026-12-11: targeted Codex edits after the review rounds (coordinator's fix queue). One Codex job per
# master folder: each listed view is EDITED as the instruction says, changing nothing else (same canvas, scale,
# position and outline unless the instruction moves a part), and written to raw/fix_edit/<view>. Claude composites
# the edit back inside a polygon with l1_edit_composite.py (or re-conforms), so pixels outside it never change.
#
#     l1_fix_edit.sh <project> <subdir|.> <label> "<refs: png;png;... or ->" "<view>|<instruction>" ...
set -u
REPO=/home/pjasicek/github/OpenYAMM
S=$REPO/level_generation/creatures/rise_of_baa/scripts
PROJECT=$1
SUB=$2
LABEL=$3
REFS=$4
shift 4
T=level_generation/creatures/$PROJECT/references_hd
if [ "$SUB" != "." ]; then
    T=$T/$SUB
fi
mkdir -p $REPO/$T/raw/fix_edit
inputs=()
list=""
n=0
for spec in "$@"; do
    view=${spec%%|*}
    hint=${spec#*|}
    n=$((n + 1))
    inputs+=("$T/$view")
    list="$list
- Input $n is $T/$view; write the edit as $T/raw/fix_edit/$view. The change: $hint"
done
reflist=""
if [ "$REFS" != "-" ]; then
    IFS=';' read -ra RA <<< "$REFS"
    for r in "${RA[@]}"; do
        n=$((n + 1))
        inputs+=("$r")
        reflist="$reflist
- Input $n ($r) is a reference only (do not write it)."
    done
fi
MSG="FANTASY-GAME ASSET RESTORATION: targeted fixes to existing character modelling reference images (views of one figure on a transparent canvas; the paint will be projected onto a fixed 3D model, so the figure's outline must stay where it is). For each input below, EDIT that image: make ONLY the stated change, so the result looks as if it had been drawn that way, with the same materials, lighting, shading and detail as the rest of the image; leave every other part pixel-for-pixel as it is; same canvas size, scale and position; the figure's outline unchanged except where the change itself says otherwise; transparent background.
$list
$reflist
Use your built-in image generation, one edit per listed view, at most one corrective regeneration per view; pick the draft that makes the change cleanly and changes least elsewhere. Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha. Raw returns go to $T/raw/fix_edit/raw_*. Append a record (inputs with sha256, prompt, outputs) to $T/generation_runs.json, and stop."
exec bash $S/l1_codex.sh "$PROJECT" "$SUB" "$LABEL" "$MSG" "${inputs[@]}"
