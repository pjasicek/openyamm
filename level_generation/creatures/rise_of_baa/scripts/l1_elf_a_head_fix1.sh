#!/bin/bash
# Lane L1, 2026-12-11 (item 22): Corrupted Elf tier A head masters, consistency pass on Codex's run1 returns: alpha
# clean, crown to one top row, mirror-pair outlines (l1_elf_a_consistency.py), conform to those outlines, then the
# finish (checks, overlays, gate sheet) and the row and width check.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
H=$C/rob_corrupted_elf_claude/references_hd/heads/masters/a
M=$H/head
V="00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png"
# the conform restarts from raw/preconform/: keep each earlier pass's sources under a numbered name
if [ -e $M/raw/preconform ]; then
    n=1
    while [ -e $M/raw/preconform_pass$n ]; do n=$((n + 1)); done
    mv $M/raw/preconform $M/raw/preconform_pass$n
    echo "moved raw/preconform to raw/preconform_pass$n"
fi
python3 $S/l1_elf_a_consistency.py $M --top 128 --anchor 320 --axis 673.5 --hshift 02_back:-40:900:980
python3 $S/conform_to_base.py --masters $M --base $M/raw/targets --views $V 2>&1 | grep -v "^$" | sed 's|.*references_hd/||'
bash $S/l1_elf_a_head_finish.sh 2>&1 | grep -v "clear 0"
python3 $S/l1_extent_rows.py --rows 150,250,350,450 $M/0*.png
python3 $S/l1_interior_alpha.py $M/0*.png
