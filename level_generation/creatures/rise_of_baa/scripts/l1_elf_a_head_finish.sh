#!/bin/bash
# Lane L1, 2026-12-11 (item 22): check and sheet the Corrupted Elf tier A head masters (heads/masters/a/head/):
# hair extent past the base views, RGB zero under alpha 0, holes, 50 % overlays on the base views (the face, ears and
# collar must sit on the base's), and the gate sheet against Maestro's heads.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
H=$C/rob_corrupted_elf_claude/references_hd/heads
M=$H/masters/a/head
B=$H/masters/a/base
V="00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png"
python3 $S/l1_hair_extent.py --base $B --masters $M $V
for v in $V; do
    python3 $S/zero_clear_rgb.py $M/$v | grep -v "^  " | sed 's|.*/||'
    python3 $S/alpha_holes.py $M/$v | head -3 | sed 's|.*/||'
done
python3 $S/l1_overlay.py $M/raw/overlay_on_base.png 0.4 $B/00_three_quarter.png $M/00_three_quarter.png \
    $B/01_front.png $M/01_front.png $B/02_back.png $M/02_back.png $B/03_left.png $M/03_left.png \
    $B/04_right.png $M/04_right.png
python3 $S/gate_sheet.py --masters $M --native $M/raw/maestro_xm1049_heads_x3.png --base $B --fit \
    --title "rob_corrupted_elf tier A head (xm1049), bareheaded, on the helmet-less base views" > /dev/null
echo "sheet $M/gate_sheet.png"
