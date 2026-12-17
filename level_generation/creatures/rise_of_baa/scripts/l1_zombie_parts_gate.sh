#!/bin/bash
# Lane L1, 2026-12-10: gate of the Plague Zombie part masters: zero RGB under alpha 0, holes, margins, one sheet.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
Z=$C/rob_zombie_claude/references_hd
files=($Z/part_shirt/0*.png $Z/part_helmet/0*.png $Z/part_boot/0*.png $Z/prop_pickaxe/0*.png)
python3 $S/zero_clear_rgb.py "${files[@]}" > /dev/null
python3 $S/alpha_holes.py "${files[@]}" | grep -v "^  " | sed "s|$Z/||"
python3 $S/l1_margins.py "${files[@]}"
python3 $S/prop_sheet.py $Z/part_shirt/gate_sheet.png --native $C/rise_of_baa/native/xm1231/standing_views.png \
    --masters $Z/00_three_quarter.png "${files[@]}" --h 420 | tail -1
