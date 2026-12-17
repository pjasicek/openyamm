#!/bin/bash
# Lane L1, 2026-12-10: conform the BODY of the V views (coordinator decision 1): winged priest tier A 02/04 (the
# crescents are their own model) and the Plague Zombie body 01-04 (helmet and boot are their own models; the shirt
# sleeves' rims outside the base are dropped). Part boxes read from rise_of_baa/work_l1/grid_v.png (canvas px).
# Look sheet: rise_of_baa/work_l1/conform_v.png.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W=$C/rob_winged_priest_claude/references_hd
Z=$C/rob_zombie_claude/references_hd
WB=$C/mm6_cle_claude/references_hd
ZB=$C/mm7_m438_claude/references_hd
python3 $S/conform_to_base.py --masters $W --base $WB --views 02_back.png --v --part-box 190,80,830,470,lowsat
python3 $S/conform_to_base.py --masters $W --base $WB --views 04_right.png --v --part-box 395,130,470,520,lowsat
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 01_front.png --v --part-box 400,30,590,198 --part-box 600,1075,730,1450,dark
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 02_back.png --v --part-box 410,30,600,200 --part-box 255,1075,410,1450,dark
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 03_left.png --v --part-box 380,10,600,140 --part-box 490,1080,640,1455,dark
python3 $S/conform_to_base.py --masters $Z --base $ZB --views 04_right.png --v --part-box 400,20,600,145 --part-box 430,1080,600,1455,dark
python3 $S/l1_conform_view.py $C/rise_of_baa/work_l1/conform_v.png 520 $W 02_back.png $W 04_right.png \
    $Z 01_front.png $Z 02_back.png $Z 03_left.png $Z 04_right.png
