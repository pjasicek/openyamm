#!/bin/bash
# STOP A2 boards: the eight corrections beside the native bitmap
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; S=$P/scripts/claude; R=$P/review/claude/stop_a2
python3 $S/sculpt.py || exit 1
python3 $S/board.py $R/1_shoulder_plates.png 0,1,2,4 800 1200 180,-130,0,-190 230,-170,0,-230 &
python3 $S/board.py $R/2_skirt_front.png 0,1 240 660 130,100 0,40 &
wait
python3 $S/board.py $R/3_mail.png 0,4 180 700 130,-100 0,0 &
python3 $S/clay.py $R/3_mail_close.png high grey Standing 0 0,60,640 420 0:0,-90:0,150:0 760 3 &
wait
python3 $S/board.py $R/4_chin.png 0,1 930 1130 125,90 0,20 &
python3 $S/board.py $R/6_boots.png 0,1,2 0 330 150,-190,0 220,-200,0 &
wait
python3 $S/clay.py $R/4_chin_close.png high grey Standing 0 B_Head 300 0:-5,-40:0,0:-35,0:35 640 4 1 &
python3 $S/pair.py $R/0_five_views.png 01234 6 grey &
wait
python3 $S/look.py $R/5_left_hand_victims_eye.png Attack 1.05,1.067,1.083,1.1,1.117,1.133,1.15,1.2,1.25,1.3 0 -2 900 0,100,1000 360
python3 $S/clay.py $R/7a_spikes.png low grey Standing 0 B_R_UpperArm 420 -90:0,-90:35,-45:15,-60:-25 640 4
python3 $S/clay.py $R/7b_butt.png low grey Standing 0 -275,0,650 260 0:0,-90:0,90:10,150:20 560 4
python3 $S/clay.py $R/7c_fingers_after_release.png low grey Attack 1.083 B_L_Hand 420 0:0,90:0,-90:0,180:20 560 4
python3 $S/clay.py $R/7d_sleeve_running.png low col Running .18 B_L_UpperArm 420 90:0,45:10,135:10,20:-20 560 4
python3 $S/clay.py $R/7e_sleeve_corpse.png low col Dead 0 B_R_UpperArm 420 -90:5,-60:20,-120:5,-30:5 560 4
python3 $S/headturn.py $R/7f_moustache_looks.png
