#!/bin/bash
# Lane L1, 2026-12-11 (elf A cap repaint): installs the five repainted views from rise_of_baa/work_l1/elf_a_cap/out/
# into rob_corrupted_elf_claude/references_hd/heads/masters/a/cap/ (same names, 1254 canvas, alpha = L7's flat cap
# render), writes the gate sheet there and prints sha256. Run l1_elf_a_cap_paint_all.sh first.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
E=$C/rob_corrupted_elf_claude
O=$C/rise_of_baa/work_l1/elf_a_cap/out
T=$E/references_hd/heads/masters/a/cap
R=$E/work/heads/cap_views_v2
M=$E/references_hd/heads/masters/a/head
mkdir -p $T
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    cp $O/$v.png $T/$v.png
done
V="01_front 00_three_quarter 03_left 04_right 02_back"
row() {
    local d=$1 list=""
    for v in $V; do list="$list,$d/$v.png"; done
    echo "${list#,}"
}
python3 $S/l1_gate_rows.py $T/gate_sheet.png 400 \
    "Maestro xm1049 (front, 3/4, side, 3/4 back, back; x6)|$E/references_hd/heads/masters/a/reviews/work_r3/maestro_heads_x6.png" \
    "NEW cap masters: 01 front, 00 three-quarter, 03 left, 04 right, 02 back|$(row $T)" \
    "L7 cap renders, flat (outline and cap = cream)|$(row $R/flat)" \
    "L7 cap renders, pre-painted|$(row $R/paint)" \
    "fix 1 head masters (old outline; face source)|$(row $M)"
python3 $S/l1_crop.py $T/gate_faces.png 250 250 1050 1050 0.6 $T/01_front.png $T/00_three_quarter.png \
    $T/03_left.png $T/04_right.png $T/02_back.png
sha256sum $T/*.png
