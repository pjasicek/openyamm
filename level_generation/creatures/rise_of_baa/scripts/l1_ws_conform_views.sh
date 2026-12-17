#!/bin/bash
# Lane L1 batch 3: the water spirit's RUN 2 views (01-04) as its 00 (l1_ws_conform.sh): uniform fit on the rows below
# the hair (--kind v --v-from 0.35, once; raw/prefit/), then the elastic warp / texture copy to the gorgon's same-named
# master, keeping as drawn the band above 0.47 (head, fins, shoulders, arms; the gorgon's snake hair and quiver reach
# the elbows) and each view's tail fluke (boxes read from the tier C gate sheet; the fluke replaces the rattle).
#     l1_ws_conform_views.sh <. | tier_b | tier_c> [view ...]
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_water_spirit_claude/references_hd/$1
shift
B=$C/mm7_m282_claude/references_hd
VIEWS=${*:-"01_front.png 02_back.png 03_left.png 04_right.png"}
declare -A POLY=(
    [01_front.png]="480,640;740,640;740,1024;480,1024"
    [02_back.png]="590,740;950,740;950,1024;590,1024"
    [03_left.png]="1536,640;1100,640;1100,795;1200,805;1200,1024;1536,1024"
    [04_right.png]="0,640;430,640;430,795;330,805;330,1024;0,1024"
)
for v in $VIEWS; do
    if [ ! -f $R/raw/prefit/$v ]; then
        python3 $S/outline_fit.py --masters $R --base $B --kind v --v-from 0.35 --apply --views $v | grep fitted
    fi
    python3 $S/conform_to_base.py --masters $R --base $B --views $v --keep-above 0.47 --keep-poly "${POLY[$v]}" \
        --note $v="kept as drawn (V changes): the band above 0.47 (head with its fins, shoulders and arms; no snake hair or quiver) and the tail fluke in place of the rattle; conformed: waist, the coil and the tail" | cut -c1-260
done
python3 $S/l1_region_iou.py $B $R 0.35 1
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$(python3 -c "print({'.':'xm1046','tier_b':'xm1047','tier_c':'xm1048'}['$(basename $R | sed 's/references_hd/./')'])")/standing_views.png \
    --base $B --fit --title "rob_water_spirit $(basename $R) (conformed: 00-04 below 0.47, fluke kept)" > /dev/null
echo "sheet $R/gate_sheet.png"
