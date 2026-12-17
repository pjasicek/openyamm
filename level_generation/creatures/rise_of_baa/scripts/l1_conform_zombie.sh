#!/bin/bash
# Lane L1, 2026-12-10: Plague Zombie body conform, round 2 (reviews r1-r3): part-shaped masks instead of boxes,
# drawn by Claude on rise_of_baa/work_l1/zh_0x.png, zb_0x.png, z00_*.png (20 px grids): the helmet is the cap's
# footprint with its lower edge above the brow and the ears (the goggles inside it); the boot is the LEFT leg only,
# from the boot top down. Everything else comes from unconformed/ (raw/preconform/), moved onto the base outline by
# the elastic warp. 02 also paints out the base's flank wound that showed through the shirt. 00 is conformed too.
# The body under the helmet and the boot (and the painted-out wound) comes from the Codex region repaint
# (raw/region_edit/, l1_region_edit_zombie.sh), used only inside those polygons; the rest of any gap is texture copy.
#     l1_conform_zombie.sh [edit]
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
Z=$C/rob_zombie_claude/references_hd
ZB=$C/mm7_m438_claude/references_hd
EDIT=${1:-}
H00="403,138;410,110;430,70;470,38;530,24;580,35;605,70;609,100;560,104;500,108;440,118;415,140"
B00="596,1118;716,1115;705,1260;712,1350;760,1390;814,1420;814,1470;622,1470;612,1300"
H01="428,203;436,180;452,150;488,120;532,118;570,136;590,176;598,203;606,232;583,232;582,214;444,214;443,232;420,232"
B01="595,1100;708,1098;700,1250;705,1330;760,1380;784,1420;777,1447;640,1450;610,1440;612,1300;600,1200"
H02="428,148;432,128;448,90;475,55;515,42;555,55;585,95;598,128;602,148;572,150;568,160;462,160;458,150"
B02="280,1138;408,1138;395,1220;372,1300;372,1457;225,1455;222,1415;255,1385;285,1300;282,1200"
W02="555,495;625,495;625,605;555,605"
H03="395,123;400,105;418,75;450,45;500,28;550,35;585,70;598,110;603,158;560,142;520,132;470,124"
B03="512,1150;652,1150;650,1420;660,1440;656,1463;400,1463;400,1430;440,1405;500,1392;522,1385;522,1160"
H04="420,166;425,140;440,100;470,62;520,38;570,38;612,50;642,80;644,114;600,122;560,128;520,132;480,142;440,162"
B04="542,1135;602,1135;612,1290;650,1335;700,1350;724,1370;724,1400;600,1403;560,1401;545,1330"
# the edit regions: the part polygons, grown by about 30 px (the base head and leg reach past the drawn parts)
grow() {
    python3 -c "
import sys
pts=[tuple(map(float,p.split(','))) for p in sys.argv[1].split(';')]
cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
out=[]
for x,y in pts:
    dx,dy=x-cx,y-cy; n=max(1e-6,(dx*dx+dy*dy)**0.5)
    out.append(f'{x+30*dx/n:.0f},{y+30*dy/n:.0f}')
print(';'.join(out))" "$1"
}
ed() {
    E=()
    if [ -n "$EDIT" ]; then
        E=(--from-edit "$1=$Z/raw/region_edit/$1@$(grow "$2")|$(grow "$3")${4:+|$4}")
    fi
}
ed 00_three_quarter.png "$H00" "$B00"
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 00_three_quarter.png --v --part-poly "$H00" --part-poly "$B00" \
    --note 00_three_quarter.png="helmet and left boot masked (own models); legs conformed to the base (were 33-41 px off)" "${E[@]}"
ed 01_front.png "$H01" "$B01"
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 01_front.png --v --part-poly "$H01" --part-poly "$B01" \
    --note 01_front.png="helmet (above the eyes) and left boot (from the boot top) masked" "${E[@]}"
ed 02_back.png "$H02" "$B02" "$W02"
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 02_back.png --v --part-poly "$H02" --part-poly "$B02" \
    --paint-out "$W02" \
    --note 02_back.png="helmet (above the ears and nape) and left boot masked; the base's flank wound painted out of the shirt" "${E[@]}"
ed 03_left.png "$H03" "$B03"
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 03_left.png --v --part-poly "$H03" --part-poly "$B03" \
    --note 03_left.png="helmet (lower edge above the brow and the ear) and the near left boot masked; far right shin and eye kept" "${E[@]}"
ed 04_right.png "$H04" "$B04"
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 04_right.png --v --part-poly "$H04" --part-poly "$B04" \
    --note 04_right.png="helmet with the goggles (lower edge above the brow) and the far left boot masked; the near bare right leg kept" "${E[@]}"
