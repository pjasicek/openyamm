#!/bin/bash
# Grip check (titan sword, plague zombie pickaxe): side-by-side before/after sheets and check_viewer on the grip-check
# viewers and both project review viewers (review server on 127.0.0.1:8912).
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
G=$C/rise_of_baa/scripts
T=$C/rob_titan_claude/review/grip_check
Z=$C/rob_zombie_claude/review/grip_check
python3 $G/grip_before_after.py $T/before/before_a_sheet.png $T/after/after_a_sheet.png $T/before_after_world.png
python3 $G/grip_before_after.py $T/before/handframe/before_a_sheet.png $T/after/handframe/after_a_sheet.png $T/before_after_handframe.png
python3 $G/grip_before_after.py $T/before/l7_grip.png $T/after/l7_grip.png $T/before_after_l7.png
python3 $G/grip_before_after.py $Z/before/before_c_sheet.png $Z/after/after_c_sheet.png $Z/before_after_world.png
python3 $G/grip_before_after.py $Z/before/handframe/before_c_sheet.png $Z/after/handframe/after_c_sheet.png $Z/before_after_handframe.png
python3 $G/grip_before_after.py $Z/before/l7_grip.png $Z/after/l7_grip.png $Z/before_after_l7.png
for u in rob_titan_claude/review/grip_check/viewer rob_zombie_claude/review/grip_check/viewer rob_titan_claude/review/viewer \
    rob_zombie_claude/review/viewer; do
    timeout 400 node $C/claude_shared/check_viewer.mjs http://127.0.0.1:8912/level_generation/creatures/$u/index.html 240 \
        > /dev/null 2>&1
    echo "check_viewer $u exit $?"
done
