#!/bin/bash
# Lane L1 batch 3: the water spirit 00 correctives keep the gorgon's pose but are drawn ~3 % larger and shifted, with
# a thicker tail (lower-band IoU 0.73-0.80). As for the Fallen Angel (coordinator, 2026-12-10): uniform fit on the
# rows below the hair (--kind v --v-from 0.35), then the elastic warp / texture copy to the gorgon's 00, keeping the
# V changes as drawn: the head, shoulders and arms band (the gorgon's snake hair and quiver reach down to the elbows,
# so a lower keep band would fill them in, --keep-above 0.47) and the tail fluke in place of the rattle.
# The fit runs once (raw/prefit/ holds the selection); conform re-runs start from raw/preconform/.
#     l1_ws_conform.sh <. | tier_b | tier_c>
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_water_spirit_claude/references_hd/$1
B=$C/mm7_m282_claude/references_hd
if [ ! -f $R/raw/prefit/00_three_quarter.png ]; then
    python3 $S/outline_fit.py --masters $R --base $B --kind v --v-from 0.35 --apply --views 00_three_quarter.png \
        | grep fitted
fi
python3 $S/conform_to_base.py --masters $R --base $B --views 00_three_quarter.png --keep-above 0.47 \
    --keep-poly "0,640;430,640;430,795;320,805;320,1024;0,1024" \
    --note 00_three_quarter.png="kept as drawn (V changes): the band above 0.47 (head with its fin crest or spines, shoulders and arms; no snake hair or quiver) and the tail fluke in place of the rattle; conformed: waist, the coil and the tail" | cut -c1-300
python3 $S/l1_region_iou.py $B $R 0.35 1 00_three_quarter.png
python3 $S/l1_overlay_grid.py $R/00_three_quarter.png $B/00_three_quarter.png \
    $C/rise_of_baa/work_l1/b3/ws_grid_$(basename $R).png 0 0 1536 1024
