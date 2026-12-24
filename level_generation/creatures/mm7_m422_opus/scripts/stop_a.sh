#!/usr/bin/env bash
# stop_a.sh: every STOP A picture at the same time, and look_check.py in Blender
S=$(dirname "$(realpath "$0")"); C=$S/../..; V=$C/claude_shared/gltf_venv/bin/python; A=$S/../review/${OUT:-stop_a2}; mkdir -p $A; L=$S/../work/logs
$V $S/stop_a.py turn head > $L/s1.log 2>&1 & $V $S/stop_a.py hands party small > $L/s2.log 2>&1 & $V $S/stop_a.py strips > $L/s3.log 2>&1 &
$V $S/traj.py $A/attack_path.png Attack:.72 > $L/s4.log 2>&1 & $V $S/old_new_attack.py > $L/s5.log 2>&1 &
$V $S/look.py high $A/detailed.png views=front,left,back,tq at=0,0,.87 size=1.95 res=760 > $L/s6.log 2>&1 &
timeout 400 bash $C/opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup -P $C/claude_shared/look_check.py -- $S/../export/mm7_m422_plain.glb $A/look_check.png > $L/s7.log 2>&1 & wait
for i in 1 2 3 4 5 6 7; do tail -n 6 $L/s$i.log | cut -c1-260; done
