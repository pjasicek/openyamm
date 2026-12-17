#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_drake_claude/references_hd/reviews/work_r1/hue.py
for f in $C/rise_of_baa/native/xm1226/standing_views.png $C/rise_of_baa/native/xm1227/standing_views.png $C/rob_drake_claude/references_hd/00_three_quarter.png $C/rob_drake_claude/references_hd/01_front.png $C/rob_drake_claude/references_hd/04_right.png; do
    python3 "$S" "$f"
done
