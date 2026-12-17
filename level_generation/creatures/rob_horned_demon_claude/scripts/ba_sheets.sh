#!/bin/bash
# Round 2 before/after sheets: r8 (before) against r10 (after), hd_a tier, plus the B and C tiers after.
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_horned_demon_claude
r=$here/review; b=$r/before_r8; s=$r/shots_hd_a; o=$r/before_after
mkdir -p "$o"
python3 $here/scripts/hstack.py "$o/shoulders_r10.png" "$s/sh_q.png" "$s/sh_f.png" "$s/head_q.png"
python3 $here/scripts/hstack.py "$o/legs_r10.png" "$s/legs_q.png" "$s/legs_l.png"
for k in stand clips clips2 head; do
    python3 $here/scripts/before_after.py "$o/ba_$k.png" "BEFORE r8 ($k)=$b/sheet_hd_a_$k.png" \
        "AFTER r10 ($k)=$r/sheet_hd_a_$k.png"
done
python3 $here/scripts/before_after.py "$o/ba_shoulders.png" "BEFORE r8 (shoulders, head)=$r/sheet_shoulders_r8.png" \
    "AFTER r10 (shoulders, head)=$o/shoulders_r10.png"
python3 $here/scripts/before_after.py "$o/tiers_r10.png" "A gold / molten orange=$r/sheet_hd_a_stand.png" \
    "B bronze / crimson=$r/sheet_hd_b_stand.png" "C pale steel / blue=$r/sheet_hd_c_stand.png" \
    "A legs fur close-up=$o/legs_r10.png"
