#!/usr/bin/env bash
# dark_view.sh [views] [px] [size]: head close up before (work/before_dark) and now, tiers a, b, c -> work/dark/view.png; rows: before a, now a, before b, now b, before c, now c
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; B=$P/work/before_dark/maps; M=$P/work/maps; H=$P/work/head; mkdir -p $P/work/dark; r=()
for t in a b c; do r+=($H/v_was2.npz:$B/tier_ske_head_$t.png:$B/ske_head_normal.png:$B/ske_head_glow.png $H/v_new.npz:$M/tier_ske_head_$t.png:$M/ske_head_normal.png:$M/ske_head_glow.png); done
$P/scripts/hv.sh $P/work/dark/view.png ${2:-420} ${3:-.92} ${1:-0:0,40:5,-60:0,0:-15,150:-10} "${r[@]}"
