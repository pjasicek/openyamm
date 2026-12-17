#!/bin/bash
# Reviewer 3: base-outline contour sheets for every tier (half scale) of the five R sets.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_troglodyte_claude/references_hd/reviews/work_r3/r3_contour.py

run() {
    local proj=$1 tierdir=$2 base=$3 tag=$4
    local work=$C/$proj/references_hd/reviews/work_r3
    python3 "$S" "$C/$proj/references_hd/$tierdir" "$base" "$work/${tag}_contour.png" 0.5
}

T=$C/rob_troglodyte_claude/references_hd/base_masters
run rob_troglodyte_claude . "$T" tier_a
run rob_troglodyte_claude tier_b "$T" tier_b
run rob_troglodyte_claude tier_c "$T" tier_c
run rob_crimson_lord_claude . "$C/mm7_m422_claude/references_hd" tier_a
run rob_ancient_vampire_claude . "$C/mm9_nosferatu_claude/references_hd" tier_a
W=$C/mm7_m430_claude/references_hd
run rob_wraith_claude . "$W" tier_a
run rob_wraith_claude tier_b "$W" tier_b
run rob_wraith_claude tier_c "$W" tier_c
G=$C/mm7_m282_claude/references_hd
run rob_gorgon_claude . "$G" tier_a
run rob_gorgon_claude tier_b "$G" tier_b
run rob_gorgon_claude tier_c "$G" tier_c
echo done
