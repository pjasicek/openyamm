#!/usr/bin/env bash
# review pictures of STOP A from work/clips.npz: turnaround beside the masters, head, hands, strips of every clip, the victim's view, paths of staff head and palm
P=$(dirname "$(dirname "$(realpath "$0")")"); PY=$P/../claude_shared/gltf_venv/bin/python; F="$PY $P/scripts/film.py"; T=$P/work/tmp; R=$P/review; M=$P/references_hd
$F $T/turn.png "Standing:front:f0:2.15" "Standing:left:f0:2.15" "Standing:back:f0:2.15" "Standing:tqr:f0:2.15" res=900 cols=4
python3 $P/scripts/mont.py $T/turn.png 900 4; python3 $P/scripts/sheet.py $R/stopA_turnaround.png 900 $M/01_front.png $M/03_left.png $M/02_back.png $M/00_three_quarter.png $R/lead_native/m460_stand.png / $T/turn.png
$F $T/head.png "Standing:front@H:f0" "Standing:tqr@H:f0" "Standing:left@H:f0" "Standing:low@H:f0" "Standing:back@H:f0" "Standing:tq@H:f0::20/10" "Standing:tqr@H:f0::-20/-10" "Attack:front@H:f17" res=640; python3 $P/scripts/mont.py $T/head.png 640 4; mv $T/head.png $R/stopA_head.png
$F $T/hands.png "Standing:front@R:f0" "Standing:right@R:f0" "Standing:back@R:f0" "Standing:tqr@L:f0" "Standing:back@L:f0" "Attack:front@L:f17" "Attack:tqr@L:f17" "Cast:front@R:f19" res=520; python3 $P/scripts/mont.py $T/hands.png 520 4; mv $T/hands.png $R/stopA_hands.png
$F $R/stopA_attack_cast_strike.png "Attack:tqr:0,6,10,13,15,17,20,26,34" "Attack:left:0,6,10,13,15,17,20,26,34" "Cast:tqr:0,8,14,16,17,19,22,28,36" "Cast:left:0,8,14,16,17,19,22,28,36" "Strike:tqr:0,6,10,13,15,17,20,26,34" "Strike:left:0,6,10,13,15,17,20,26,34" res=290
$F $R/stopA_victim_view.png "Attack:0/3:15,16,17,18,19:2.2" "Cast:0/3:17,18,19,20,21:2.2" "Strike:0/3:15,16,17,18,19:2.2" res=480
$F $R/stopA_walk_jog_hit_fidget.png "Walking:tqr:0,3,6,9,12,15,18,21,24" "Walking:btr:0,3,6,9,12,15,18,21,24" "Jog:tqr:0,2,4,6,8,10,12,14,16" "Jog:btr:0,2,4,6,8,10,12,14,16" "Hit:tqr:0,3,6,9,12,14,16,18,20" "Fidget:tqr:0,8,16,24,34,44,54,64,74" res=290
$F $R/stopA_death.png "Death:tqr:0,6,10,14,20,30,36,42,48,72" "Death:left:0,6,10,14,20,30,36,42,48,72" "Death:btq:0,6,10,14,20,30,36,42,48,72" "Death:high:0,6,10,14,20,30,36,42,48,72" res=260
$F $R/stopA_cloth_top.png "Attack:top:0,8,12,15,17,20,24,30,38" "Cast:top:0,8,14,17,19,22,26,30,38" "Strike:top:0,8,12,15,17,20,24,30,38" "Attack:back:0,8,12,15,17,20,24,30,38" "Cast:back:0,8,14,17,19,22,26,30,38" "Strike:back:0,8,12,15,17,20,24,30,38" res=290
$PY $P/scripts/traj.py $R/stopA_paths.png Attack:.58 Cast:.63 Strike:.57
