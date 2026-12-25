#!/usr/bin/env bash
export PYTHONDONTWRITEBYTECODE=1
# review pictures and the film of STOP A2 from work/clips.npz and the detailed parts (work/view.blend)
P=$(dirname "$(dirname "$(realpath "$0")")"); PY=$P/../claude_shared/gltf_venv/bin/python; F="$PY $P/scripts/film.py"; T=$P/work/tmp; R=$P/review; M=$P/references_hd
bash $P/scripts/run.sh "S:view:stopA2_head_detail:at=0,-.03,1.56 size=.56 views=front,tqr,left,0/20 res=900 gloss=1" "S:game:stopA2_head_game:at=0,-.03,1.56 size=.56 views=front,tqr,left,0/20 res=900" "S:game:stopA2_hands:at=-.50,-.44,1.21 size=.24 views=front,tqr,left,back res=700" | tail -3
$F $T/turn.png "Standing:front:f0:2.15" "Standing:left:f0:2.15" "Standing:back:f0:2.15" "Standing:tqr:f0:2.15" res=900 cols=4
python3 $P/scripts/mont.py $T/turn.png 900 4; python3 $P/scripts/sheet.py $R/stopA2_turnaround.png 900 $M/01_front.png $M/03_left.png $M/02_back.png $M/00_three_quarter.png $R/lead_native/m460_stand.png / $T/turn.png
$F $R/stopA2_victim_view.png "Strike:0/3:13,15,16,17,18,19:2.1" "Strike:left:13,15,16,17,18,19:2.3" "Cast:0/3:15,17,18,19,20,21:2.1" "Cast:left:15,17,18,19,20,21:2.3" "Strike:top:13,15,16,17,18,19:2.1" "Cast:top:15,17,18,19,20,21:2.1" res=420
$F $R/stopA2_death.png "Death:front:7,13,20,32,38,44,50,72" "Death:left:7,13,20,32,38,44,50,72" "Death:back:7,13,20,32,38,44,50,72" "Death:right:7,13,20,32,38,44,50,72" res=320
$F $R/stopA2_corpse.png "Death:0/85@S:f72:2.5" "Death:40/12@S:f72:2.5" "Death:135/12@S:f72:2.5" "Death:180/12@S:f72:2.5" "Death:225/12@S:f72:2.5" "Death:-60/12@S:f72:2.5" res=800; python3 $P/scripts/mont.py $R/stopA2_corpse.png 800 3
$F $R/stopA2_skirt_cloth.png "Standing:front:0,30,60:2.1" "Standing:left:0,30,60:2.1" "Strike:front:10,17,24:2.1" "Strike:left:10,17,24:2.1" "Cast:front:12,19,28:2.1" "Cast:left:12,19,28:2.1" res=480
$PY $P/scripts/movie.py $R/stopA2_strike_cast_death.mp4 Strike:3:0/3,left Cast:3:0/3,left Death:2:tqr,btq:1.0
