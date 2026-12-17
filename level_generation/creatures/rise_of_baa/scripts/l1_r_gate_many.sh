#!/bin/bash
# Lane L1: l1_r_gate.sh for several tiers, then one look sheet (base 00 | new 00 per tier) for Claude to read.
#     l1_r_gate_many.sh <run1 | run2> <out sheet png> <family:sub:set> ...
set -u
RUN=$1
OUT=$2
shift 2
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
imgs=()
for spec in "$@"; do
    IFS=: read -r fam sub set <<< "$spec"
    echo "=== $fam $sub $set"
    bash $S/l1_r_gate.sh "$fam" "$sub" "$set" "$RUN" 2>&1 | sed 's|/home/pjasicek/github/OpenYAMM/level_generation/creatures/||g'
    R=$C/rob_${fam}_claude/references_hd
    [ "$sub" != "." ] && R=$R/$sub
    if [ "$RUN" = "run1" ]; then
        imgs+=("$R/raw/run1_gate.png")
    fi
done
if [ "$RUN" = "run1" ]; then
    python3 $S/prop_sheet.py "$OUT" --native "${imgs[0]}" --masters "${imgs[@]}" --h 520 > /dev/null
    echo "look sheet $OUT"
fi
