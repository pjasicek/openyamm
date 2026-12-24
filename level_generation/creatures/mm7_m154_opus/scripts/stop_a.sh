#!/usr/bin/env bash
# stop_a.sh: rig, clips, every gate and the review pictures of the clay stage; log work/logs/stop_a.txt
D=$(dirname "$(realpath "$0")"); export TAIL=60; P=$(dirname "$D")
{ bash "$D/bl.sh" "rig_mesh.py" "py:clips.py" "py:clay.py" "py:path.py review/a_path.png" "py:../../opus_wave/check_glb.py work/clay.glb" "py:../../claude_shared/gait_gate.py work/clay.glb"
bash "$D/bl.sh" "gate.py Attack" "gate.py Hit Death" "../../opus_wave/see_through.py work/clay.glb" "gate.py Standing Walking Running Fidget" "py:stretch.py" -- "cover.py Attack Hit" "cover.py Death Walking Running Fidget Standing" "py:winding.py" -- \
 "strip.py review/a_turn.png Standing:front:@0 Standing:left:@0 Standing:back:@0 Standing:tq:@0 zoom=1.95,1.45,.9 cols=4 px=4000" \
 "strip.py review/a_head.png Standing:front:@0 Standing:tq:@0 Standing:left:@0 Standing:-45/0:@0 cols=4 at=B_Head zoom=.40,.40,.04 px=3200" \
 "strip.py review/a_hands.png Standing:left:@0 Standing:-90/0:@0 Attack:front:@.8 Attack:-60/0:@.8 Standing:front:@0 Standing:-150/0:@0 Attack:right:@.8 Attack:60/30:@.8 cols=4 at=B_R_Hand zoom=.24,.24,0 px=3200" \
 "strip.py review/a_drawhand.png Attack:60/0:.2,.3,.37,.47,.53,.8,.87,1 Attack:left:.2,.3,.37,.47,.53,.8,.87,1 at=B_L_Hand zoom=.34,.34,0 px=4000" \
 "strip.py review/a_attack.png Attack:front:.0,.13,.23,.3,.37,.47,.53,.67,.8,.87,1,1.23 Attack:left:.0,.13,.23,.3,.37,.47,.53,.67,.8,.87,1,1.23 Attack:right:.0,.13,.23,.3,.37,.47,.53,.67,.8,.87,1,1.23 zoom=2.05,1.6,.95 px=4400" \
 "strip.py review/a_gaits.png Walking:left:12 Walking:front:12 Running:left:12 Running:front:12 zoom=2.0,1.8,.92 px=4400" -- \
 "strip.py review/a_neck.png Attack:front:.2,.3,.47,.67,.8,1 Attack:40/15:.2,.3,.47,.67,.8,1 Attack:-120/15:.2,.3,.47,.67,.8,1 at=B_Neck zoom=.42,.42,-.02 px=3600" \
 "strip.py review/a_other.png Hit:tqr:12 Fidget:front:12 Fidget:tqr:12 zoom=2.0,1.8,.9 px=4400" \
 "strip.py review/a_death.png Death:front:0,.13,.27,.4,.5,.6,.7,.8,.93,1.2 Death:right:0,.13,.27,.4,.5,.6,.7,.8,.93,1.2 Death:tq:0,.13,.27,.4,.5,.6,.7,.8,.93,1.2 Death:top:0,.13,.27,.4,.5,.6,.7,.8,.93,1.2 zoom=2.0,2.1,.8 px=4400" \
 "../../claude_shared/look_check.py $P/work/clay.glb $P/review/a_look.png --size 420"; } > "$P/work/logs/stop_a.txt" 2>&1
