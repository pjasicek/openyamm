#!/bin/bash
# all STOP A pictures from work/rig.npz and work/clips.npz into review/ (no Blender)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus; S=$P/scripts; R=$P/review; T=$P/work/tmp; V=$P/../claude_shared/gltf_venv/bin/python
w() { $V $S/wrap.py "$1" "$2" "$3"; }
$V $S/film.py $T/turn.png Standing:front:f0:2.0 Standing:tqr:f0:2.0 Standing:right:f0:2.0 Standing:btr:f0:2.0 Standing:back:f0:2.0 res=720; w $T/turn.png 720 5; $V $S/compare.py turn
$V $S/film.py $R/a_head.png Standing:front@H:f0:.42 Standing:tqr@H:f0:.42 Standing:right@H:f0:.42 Standing:tq@H:f0:.42 Standing:back@H:f0:.42 Standing:low@H:f0:.42 res=760; w $R/a_head.png 760 3
$V $S/film.py $T/head4.png Standing:front@H:f0:.36 Standing:tq@H:f0:.36 Standing:right@H:f0:.36 Standing:btr@H:f0:.36 res=704; w $T/head4.png 704 4; $V $S/compare.py head
$V $S/film.py $R/a_hands.png Standing:front@R:f0:.36 Standing:right@R:f0:.36 Standing:top@R:f0:.36 Standing:btq@R:f0:.36 Standing:front@L:f0:.36 Standing:left@L:f0:.36 Standing:top@L:f0:.36 Standing:btr@L:f0:.36 res=560; w $R/a_hands.png 560 4
$V $S/film.py $R/a_attack.png Attack:front:0,5,10,14,17,20,23,26,32,38,45 Attack:right:0,5,10,14,17,20,23,26,32,38,45 Attack:front@R:18,19,20,21,22:.5 Attack:right@R:18,19,20,21,22:.5 Attack:front@L:18,19,20,21,22:.5 Attack:left@L:18,19,20,21,22:.5 res=300
$V $S/film.py $T/attack_side.png Attack:right:0,8,14,18,21,24,30,38 res=330; $V $S/compare.py attack
$V $S/film.py $R/a_cast.png Cast:front:0,5,10,15,19,22,24,26,32,40,48 Cast:right:0,5,10,15,19,22,24,26,32,40,48 Cast:btq:0,5,10,15,19,22,24,26,32,40,48 res=300
$V $S/film.py $R/a_gaits.png Walking:front:8 Walking:right:8 Walking:back:8 Running:front:8 Running:right:8 Running:back:8 res=330
$V $S/film.py $R/a_death.png Death:right:0,5,10,15,20,25,30,40,52:2.5 Death:tq:0,5,10,15,20,25,30,40,52:2.5 Death:left:0,5,10,15,20,25,30,40,52:2.5 Death:high:0,5,10,15,20,25,30,40,52:2.5 res=330
$V $S/film.py $R/a_hit_fidget.png Hit:front:0,2,4,6,8,11,14,18 Hit:right:0,2,4,6,8,11,14,18 Fidget:front:8 Fidget:right:8 res=330
$V $S/traj.py $R/a_trajectory.png Attack:.67 Cast:.73
$V $S/looks.py $R/a_looks.png
