#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_drake_claude/references_hd/reviews/work_r1/hue.py
for d in rob_earth_elemental_claude/references_hd rob_earth_elemental_claude/references_hd/tier_c rob_dragon_claude/references_hd rob_drake_claude/references_hd; do
    for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
        echo -n "$d $v: "
        python3 "$S" "$C/$d/$v.png" all
    done
done
