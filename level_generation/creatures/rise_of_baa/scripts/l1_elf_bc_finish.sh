#!/bin/bash
# Lane L1, 2026-12-11 (item 22): finish a Corrupted Elf tier B or C master set (paint-only edits of L7's shell renders):
# conform to the render's alpha exactly (conform_to_base.py; sources kept in <set>/raw/preconform/), RGB 0 under
# alpha 0, holes, interior alpha, 50 % overlays on the renders, and the gate sheet against Maestro.
#     l1_elf_bc_finish.sh <b | c> <head | bust | body>
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
H=$C/rob_corrupted_elf_claude/references_hd/heads
T=$1
SET=$2
R=$H/masters/$T/$SET
V=$H/shell_views_v4/$T/$SET
case $T in
    b) NAT=$H/masters/b/raw/maestro_xm1050_tops_x2.png; NAME="B Corrupted Marksman (xm1050)" ;;
    c) NAT=$H/masters/c/raw/maestro_xm1051_x2.png; NAME="C Corrupted Sharpshooter (xm1051)" ;;
    *) echo "unknown tier $T"; exit 2 ;;
esac
W="01_front.png 02_back.png 03_left.png 04_right.png"
python3 $S/conform_to_base.py --masters $R --base $V --views $W 2>&1 | grep -v "^$" | sed 's|.*references_hd/||'
for v in $W; do
    python3 $S/zero_clear_rgb.py $R/$v | grep -v "^  " | grep -v "clear 0" | sed 's|.*/||'
    python3 $S/alpha_holes.py $R/$v | head -3 | sed 's|.*/||'
done
python3 $S/l1_interior_alpha.py $R/01_front.png $R/02_back.png $R/03_left.png $R/04_right.png
python3 $S/l1_overlay.py $R/raw/overlay_on_render.png 0.3 $V/01_front.png $R/01_front.png $V/02_back.png \
    $R/02_back.png $V/03_left.png $R/03_left.png $V/04_right.png $R/04_right.png
python3 $S/gate_sheet.py --masters $R --native $NAT --base $V --fit \
    --title "rob_corrupted_elf tier $NAME $SET, paint on L7's shell_views_v4" > /dev/null
echo "sheet $R/gate_sheet.png"
