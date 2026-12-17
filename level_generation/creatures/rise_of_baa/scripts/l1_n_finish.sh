#!/bin/bash
# Lane L1 batch 3: finish an N family's tier A masters after RUN 2: zero the RGB under alpha 0, alpha holes, sizes,
# gate sheet (Maestro over the five masters).
#     l1_n_finish.sh <family> <maestro set>
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_$1_claude/references_hd
if [ ! -s $R/codex_last_message_run2.md ]; then
    echo "$1: RUN 2 not finished"
    exit 1
fi
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    python3 $S/zero_clear_rgb.py $R/$v.png | grep -v "^  " | sed 's|.*/||'
    python3 $S/alpha_holes.py $R/$v.png | head -3 | sed 's|.*/||'
done
python3 $S/l1_sizes.py $R | sed 's|.*references_hd|references_hd|'
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$2/standing_views.png \
    --title "rob_$1 $2 (N, run 2)" > /dev/null
echo "sheet $R/gate_sheet.png"
