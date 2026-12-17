#!/bin/bash
# Reviewer 3: run r3_review.py for every tier of the five R sets.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_troglodyte_claude/references_hd/reviews/work_r3/r3_review.py
N=$C/rise_of_baa/native

run() {
    local proj=$1 tierdir=$2 base=$3 xm=$4 tag=$5
    local work=$C/$proj/references_hd/reviews/work_r3
    mkdir -p "$work"
    echo "===== $proj $tag ($xm)"
    python3 "$S" "$C/$proj/references_hd/$tierdir" "$base" "$N/$xm" "$work/$tag"
}

T=$C/rob_troglodyte_claude/references_hd/base_masters
run rob_troglodyte_claude . "$T" xm1214 tier_a
run rob_troglodyte_claude tier_b "$T" xm1215 tier_b
run rob_troglodyte_claude tier_c "$T" xm1216 tier_c

run rob_crimson_lord_claude . "$C/mm7_m422_claude/references_hd" xm1218 tier_a
run rob_ancient_vampire_claude . "$C/mm9_nosferatu_claude/references_hd" xm1219 tier_a

W=$C/mm7_m430_claude/references_hd
run rob_wraith_claude . "$W" xm1223 tier_a
run rob_wraith_claude tier_b "$W" xm1224 tier_b
run rob_wraith_claude tier_c "$W" xm1225 tier_c

G=$C/mm7_m282_claude/references_hd
run rob_gorgon_claude . "$G" xm1100 tier_a
run rob_gorgon_claude tier_b "$G" xm1101 tier_b
run rob_gorgon_claude tier_c "$G" xm1102 tier_c
