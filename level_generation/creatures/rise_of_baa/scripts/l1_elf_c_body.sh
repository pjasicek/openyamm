#!/bin/bash
# Lane L1, 2026-12-11 (item 22): finish the Corrupted Elf tier C body masters: scale the 1254 returns to 2048,
# conform to L7's body renders with the usual checks (l1_elf_bc_finish.sh), put the frozen bust paint over the hood
# and head, then the overlay and the gate sheet again.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
H=$C/rob_corrupted_elf_claude/references_hd/heads
R=$H/masters/c/body
V=$H/shell_views_v4/c/body
python3 $S/l1_elf_c_body.py prep
bash $S/l1_elf_bc_finish.sh c body
python3 $S/l1_elf_c_body.py composite
for v in 01_front.png 02_back.png 03_left.png 04_right.png; do
    python3 $S/zero_clear_rgb.py $R/$v | grep -v "^  " | grep -v "clear 0" | sed 's|.*/||'
done
python3 $S/l1_interior_alpha.py $R/01_front.png $R/02_back.png $R/03_left.png $R/04_right.png
python3 $S/l1_overlay.py $R/raw/overlay_on_render.png 0.3 $V/01_front.png $R/01_front.png $V/02_back.png \
    $R/02_back.png $V/03_left.png $R/03_left.png $V/04_right.png $R/04_right.png
python3 $S/gate_sheet.py --masters $R --native $H/masters/c/raw/maestro_xm1051_x2.png --base $V --fit \
    --title "rob_corrupted_elf tier C Corrupted Sharpshooter (xm1051) body, paint on L7's shell_views_v4" > /dev/null
echo "sheet $R/gate_sheet.png"
