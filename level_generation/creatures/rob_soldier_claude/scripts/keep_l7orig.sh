#!/usr/bin/env bash
# Keep the first run of the Bip01 copy before the prop subdivision (L7's 8-step grid) as l7orig_*.
O=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/review/grip_audit
for tag in installed v2; do
    for t in a b; do
        for ext in json png log; do
            cp "$O/l7_${tag}_${t}.$ext" "$O/l7orig_${tag}_${t}.$ext"
        done
    done
done
ls "$O" | grep l7orig
