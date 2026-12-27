#!/bin/bash
# all STOP A pictures from work/rig.npz and work/clips.npz into review/ (no Blender)
S=$(dirname "$(realpath "$0")"); P=$S/..; R=$P/review; T=$P/work/tmp; V=$P/../claude_shared/gltf_venv/bin/python; g="gain=1.4"
$V $S/film.py $T/turn.png Standing:front:f0:2.2 Standing:tq:f0:2.2 Standing:right:f0:2.2 Standing:btr:f0:2.2 Standing:back:f0:2.2 res=720 $g; $V $S/wrap.py $T/turn.png 720 5; $V $S/sheets.py turn
$V $S/film.py $T/head4.png Standing:front@H:f0:.62 Standing:tq@H:f0:.62 Standing:right@H:f0:.62 Standing:back@H:f0:.62 Standing:front@H:f0:.30 Standing:tq@H:f0:.30 Standing:right@H:f0:.30 Standing:0/-12@H:f0:.30 res=640 $g; $V $S/wrap.py $T/head4.png 640 4; $V $S/sheets.py head
$V $S/film.py $R/a_hands.png Standing:front@R:f0:.36 Standing:right@R:f0:.36 Standing:btq@R:f0:.36 Attack:front@R:f18:.36 Standing:front@L:f0:.36 Standing:left@L:f0:.36 Standing:btr@L:f0:.36 Cast:front@L:f24:.36 res=560 $g; $V $S/wrap.py $R/a_hands.png 560 4
$V $S/film.py $T/att.png Attack:front:0,4,8,12,15,17,18,20,24,28,33,39 Attack:right:0,4,8,12,15,17,18,20,24,28,33,39 res=300 $g; $V $S/sheets.py attack
$V $S/film.py $R/a_attack_hit.png Attack:front@R:16,17,18,19,20:.6 Attack:right@R:16,17,18,19,20:.6 Attack:front:16,17,18,19,20:1.5 res=420 $g
$V $S/victim.py $R/a_attack_victim.png 14,16,17,18,19,20,24
$V $S/film.py $T/cast.png Cast:front:0,6,12,18,22,24,28,34,40,46,51 Cast:left:0,6,12,18,22,24,28,34,40,46,51 Cast:back:0,6,12,18,22,24,28,34,40,46,51 res=300 $g; $V $S/sheets.py cast
$V $S/film.py $R/a_gaits.png Walking:front:8 Walking:right:8 Walking:back:8 Running:front:8 Running:right:8 Running:back:8 res=330 $g
$V $S/film.py $R/a_death.png Death:right:0,4,8,12,16,20,24,29,34,52:2.5 Death:tq:0,4,8,12,16,20,24,29,34,52:2.5 Death:left:0,4,8,12,16,20,24,29,34,52:2.5 Death:high:0,4,8,12,16,20,24,29,34,52:2.5 res=300 $g
$V $S/film.py $R/a_hit_fidget.png Hit:front:0,2,4,6,8,11,14,19 Hit:right:0,2,4,6,8,11,14,19 Fidget:front:8 Fidget:left:8 res=330 $g
$V $S/film.py $R/a_dead.png Dead:high:f0:2.2 Dead:left:f0:2.2 Dead:right:f0:2.2 Dead:top:f0:2.2 res=700 $g; $V $S/wrap.py $R/a_dead.png 700 4
$V $S/looks.py $R/a_looks.png; $V $S/traj.py $R/a_trajectory.png Attack:.6 Cast:.8
