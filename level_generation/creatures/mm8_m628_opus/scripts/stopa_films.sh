#!/usr/bin/env bash
# stopa_films.sh: strips and films of every clip, the blow frame by frame, close-ups, look corners -> review/stopA/. Two heavy places at most.
P=$(dirname "$(dirname "$(realpath "$0")")"); V=$P/../claude_shared/gltf_venv/bin/python; A=review/stopA; F=work/film_final.npz; W=$P/../opus_wave
s() { echo "film.py $F $A/$1 $2 views=side,quarter,eyes stills=8 cell=340x340 zoom=2.1 fov=42 ${3:-}"; }
bash $P/scripts/bl.sh "$(s 4_walk Walk)" "$(s 4_run Run)" "$(s 4_hit Hit)" "$(s 4_death Death 'zoom=2.6')" "$(s 4_stand Standing)" "$(s 4_fidget Fidget)" > $P/work/tmp/fa.txt 2>&1 &
bash $P/scripts/bl.sh "film.py $F work/tmp/att_all Attack views=eyes,side,quarter stills=41 mp4=1 cell=340x340 zoom=2.15 fov=44" "film.py $F work/tmp/att_big Attack views=eyes frames=2,7,11,15,19,25,27,29 mp4=0 cell=560x620 fov=50 look=1.12" "film.py $F work/tmp/small Standing views=front,quarterR,side,back frames=0,1 mp4=0 cell=640x640 zoom=1.92" \
 "grey.py work/tmp/h_h.png s_poseH which=high view=0:0,-45:5,-90:0,90:0,180:5,0:75 at=.008,0,1.55 size=.62 res=520" "grey.py work/tmp/h_l.png s_poseL which=low view=0:0,-45:5,-90:0,90:0,180:5,0:75 at=.008,0,1.55 size=.62 res=520" "grey.py work/tmp/h_o.png s_poseO which=low cull=0 view=0:0,-45:5,-90:0,90:0,180:5,0:75 at=.008,-.03,1.58 size=.62 res=520" > $P/work/tmp/fb.txt 2>&1 &
wait
$V $P/scripts/rows.py $P/work/tmp/att_all.png 8 340x340 3 0 $P/$A/4_attack_every_frame.png; $V $P/scripts/eyes_sheet.py
cp $P/work/tmp/att_all.mp4 $P/$A/4_attack.mp4
bash $W/leadg_stills.sh $P/work/body.glb $P/work/tmp/st_g Standing:0 grip1=-90:0:B_L_Hand:.26,grip2=0:0:B_L_Hand:.26,grip3=90:0:B_L_Hand:.26,grip4=180:0:B_L_Hand:.26,fist1=-90:0:B_R_Hand:.26,fist2=20:10:B_R_Finger2:.26,foot1=0:20:B_L_Foot:.42,foot2=90:5:B_L_Foot:.42,foot3=-90:10:B_R_Foot:.42 > $P/work/tmp/sg.txt 2>&1 &
bash $W/leadg_stills.sh $P/work/body.glb $P/work/tmp/st_d Attack:25 draw1=0:0:B_R_Hand:.34,draw2=-90:0:B_R_Hand:.34,draw3=180:30:B_R_Hand:.34,bow1=-90:0:B_L_Hand:.34,bow2=90:0:B_L_Hand:.34,sh1=0:0:B_R_UpperArm:.5,sh2=90:0:B_L_UpperArm:.5,sh3=180:10:B_Neck:.7,knee=-90:0:B_L_Calf:.7 > $P/work/tmp/sd.txt 2>&1 &
wait; cp $P/work/tmp/st_g/close.png $P/$A/3_hands_feet_grip.png; cp $P/work/tmp/st_d/close.png $P/$A/3_draw_close.png
STEP=1 bash $W/leadg_film.sh mm8_m628 $P/work/look.glb $P/work/film/look Look > $P/work/tmp/lk.txt 2>&1
