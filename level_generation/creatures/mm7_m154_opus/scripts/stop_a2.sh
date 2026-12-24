#!/usr/bin/env bash
# stop_a2.sh: the detailed mesh posed, and the pictures of STOP A2 (review/a2_*.png); after stop_a.sh. Log work/logs/stop_a2.txt
D=$(dirname "$(realpath "$0")"); export TAIL=40; H="mesh=high"; HD="cols=4 at=B_Head zoom=.36,.36,.0 off=0,0,-.01 px=4000"; V="Standing:front:@0 Standing:tq:@0 Standing:left:@0 Standing:back:@0"
{ bash "$D/bl.sh" "high_rig.py"
bash "$D/bl.sh" "strip.py review/a2_head_colour.png $V $H $HD" "strip.py review/a2_head_clay.png $V $H clay=1 $HD" "over.py work/high.blend review/a2_head_master.png head" -- \
 "strip.py review/a2_turn.png Standing:front:@0 Standing:left:@0 Standing:back:@0 Standing:tq:@0 $H zoom=1.95,1.45,.9 cols=4 px=4000" "strip.py review/a2_turn_clay.png Standing:front:@0 Standing:left:@0 Standing:back:@0 Standing:tq:@0 $H clay=1 zoom=1.95,1.45,.9 cols=4 px=4000" -- \
 "strip.py review/a2_boots.png Standing:front:@0 Standing:tq:@0 Standing:left:@0 Standing:btq:@0 $H cols=4 at=B_L_Calf zoom=.80,.80,.0 off=-.08,0,-.13 px=4000" "strip.py review/a2_wrist.png Standing:left:@0 Standing:tq:@0 Standing:-20/0:@0 Standing:back:@0 $H cols=4 at=B_L_Hand zoom=.26,.26,.0 px=3600" -- \
 "strip.py review/a2_raised.png Attack:front:@.233 Attack:back:@.233 Attack:front:@.3 Attack:left:@.3 Attack:back:@.3 Attack:btq:@.3 $H cols=3 at=B_L_UpperArm zoom=.6,.6,-.02 px=3600" "strip.py review/a2_raised_game.png Attack:front:@.233 Attack:back:@.233 Attack:front:@.3 Attack:left:@.3 Attack:back:@.3 Attack:btq:@.3 cols=3 at=B_L_UpperArm zoom=.6,.6,-.02 px=3600"; } > "$(dirname "$D")/work/logs/stop_a2.txt" 2>&1
