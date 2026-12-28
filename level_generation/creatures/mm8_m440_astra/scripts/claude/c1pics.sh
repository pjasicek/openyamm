P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; C=$P/scripts/claude; O=$P/review/claude/c1; M=$P/work/c/M440.npz; export OMP_NUM_THREADS=2
ARMS=ArmR,PalmR,DigitR0,DigitR1,DigitR2,DigitR3,DigitR4,ArmL,PalmL,DigitL0,DigitL1,DigitL2,DigitL3,DigitL4,"Bicep pelt","Bicep bone","Bicep cord",Wrap,"Wrap cord",Cuff,"Plate stud"
python3 $C/beside.py $O/01_profile_chest_overlay.png -350,450,700,1480 90 dx=15 k=1 "hide=$ARMS" &
python3 $C/beside.py $O/02_profile_whole.png -450,450,0,1480 90 dx=15 k=.95 &
python3 $C/beside.py $O/03_front_whole.png -450,450,0,1480 0 k=.95 &
python3 $C/beside.py $O/04_back_whole.png -450,450,0,1480 180 k=.95 & wait
python3 $C/shots.py $M $O/05_head_six_sides.png club=0 size=620x620 width=520 persp=1400 cols=4 on=B_Head off=0,0,20 col=0 Standing:f0:0 Standing:f0:45 Standing:f0:90 Standing:f0:135 Standing:f0:180 Standing:f0:-45 Standing:f0:0:-30 Standing:f0:30:35 &
python3 $C/beside.py $O/06a_helmet_side_beside_sprite.png -150,400,1050,1480 90 k=1.5 dx=15 &
python3 $C/beside.py $O/06b_helmet_front_back_beside_sprite.png -200,300,1100,1480 0,180 k=1.4 dx=0 &
python3 $C/shots.py $M $O/07_arms.png size=600x600 width=760 cols=4 on=B_Spine2 off=0,-120,0 club=0 Standing:f0:0 Standing:f0:90 Standing:f0:-90 Standing:f0:180 &
python3 $C/shots.py $M $O/08_skirt_attack_walk.png club=0 size=560x560 width=1000 cols=5 on=B_Pelvis off=0,-120,0 Attack:f57:0 Attack:f57:-45 Attack:f57:90 Attack:f57:180 Attack:f70:0 Walking:f22:0 Walking:f22:-45 Walking:f22:180 Walking:f50:0 Sprint:f30:0 & wait
python3 $C/spritepose.py $O/09_attack_front.png 0 0 Attack 2400 aa:20 ab:36 ac:43 ad:51 ae:62 af:68 ag:78 ah:88 &
python3 $C/spritepose.py $O/10_attack_side.png 2 90 Attack 2600 aa:20 ab:36 ac:43 ad:51 ae:62 af:68 ag:78 ah:88 &
python3 $C/spritepose.py $O/11_hit_front.png 0 0 Hit 2400 na:4 nb:9 nc:12 nd:17 ne:26 &
python3 $C/spritepose.py $O/12_hit_side.png 2 90 Hit 2400 na:4 nb:9 nc:12 nd:17 ne:26 & wait
python3 $C/shots.py $M $O/13_corpse.png size=620x440 width=1700 cols=4 on=B_Spine2 Death:f46:90 Dead:0:90 Dead:0:-90 Dead:0:180 Dead:0:45:35 Dead:0:-45:35 Dead:0:180:50 Dead:0:0:60 &
python3 $C/shots.py $M $O/14_shoulders.png size=560x560 width=900 cols=5 on=B_Spine2 off=0,60,0 club=0 Attack:f34:45 Attack:f34:-45 Attack:f42:0 Attack:f48:45 Attack:f48:-135 Hit:f12:45 Hit:f12:-45 Hit:f12:0 Attack:f57:-60 Attack:f34:180 &
python3 $C/shots.py $M $O/15_walk_sprint.png size=420x460 width=1900 cols=6 Walking:f0:20 Walking:f10:20 Walking:f20:20 Walking:f30:20 Walking:f40:20 Walking:f50:20 Sprint:f0:0 Sprint:f6:0 Sprint:f13:0 Sprint:f20:0 Sprint:f27:0 Sprint:f33:0 & wait
python3 $C/turns.py $O/16_head_turns.png Standing:0 Attack:30 Attack:64 Hit:12
