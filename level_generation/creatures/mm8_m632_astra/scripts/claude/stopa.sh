#!/bin/bash
# STOP A pictures from the present export and detailed mesh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; S=$P/scripts/claude; R=$P/review/claude; T=$P/work/tmp
python3 $S/pair.py $R/stopA_five_views.png 01234 6 grey
for k in low high; do n=game; [ $k = high ] && n=detail
python3 $S/clay.py $R/stopA_head_1m_$n.png $k grey Standing 0 B_Head 430 0:0,-45:5,-90:0,45:5,90:0,180:0,0:-30,0:40 620 4 1
python3 $S/clay.py $R/stopA_hands_shot_$n.png $k grey Attack 1.0 B_L_Hand 420 0:-15,-90:0,90:0,180:20 620 4
python3 $S/clay.py $R/stopA_hands_carry_$n.png $k grey Standing 0 B_R_Hand 420 0:0,-90:0,150:10 620 3
python3 $S/clay.py $R/stopA_fist_$n.png $k grey Standing 0 B_L_Hand 300 0:0,90:0,-90:0 620 3
done
python3 $S/clay.py $R/stopA_detail_whole.png high grey Standing 0 0,60,700 1500 0:0,-45:5,-90:0,180:0,135:5 760 5
python3 $S/clay.py $R/stopA_detail_mail_boots.png high grey Standing 0 0,60,560 620 0:0,-90:0,180:0 760 3
python3 $S/clay.py $R/stopA_detail_shoulder.png high grey Standing 0 -200,30,980 460 -90:5,-30:10,-150:15 700 3
python3 $S/clay.py $R/stopA_skirt.png low col Running .45 0,20,430 560 0:0,-90:-10,180:-20,180:-50 560 4
python3 $S/headturn.py $R/stopA_head_looks.png
python3 $S/ruler.py $R/stopA_ruler_front_R.png 0 230 960 -290 -270 420
python3 $S/ruler.py $R/stopA_ruler_side.png 2 230 960 -40 0 420
echo pictures done
