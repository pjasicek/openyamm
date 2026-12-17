#!/bin/bash
# Lane L1, 2026-12-11: the Executioner head's 03_left master as the mirror of the finished 04_right (the input renders
# 03 and 04 are mirrors to 9 px). Codex's own 03 (warped and horn-fixed) is kept in raw/warp_debug/ for comparison.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_executioner_claude/references_hd/head
if [ -f $R/raw/preconform/03_left.png ]; then
    mv $R/raw/preconform/03_left.png $R/raw/warp_debug/03_left_codex_warped_preconform.png
fi
cp $R/03_left.png $R/raw/warp_debug/03_left_codex_warped_final.png
python3 $S/l1_mirror_view.py $R/04_right.png $R/03_left.png
bash $S/l1_exec_head_finish.sh 03_left.png
python3 $S/l1_mirror_check.py $R
