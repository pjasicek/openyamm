# boards of STOP C1b, grey model of export/c, into review/claude/c1b
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; C=$P/scripts/claude; O=$P/review/claude/c1b; M=$P/work/c/M440.npz; export OMP_NUM_THREADS=2; mkdir -p $O
python3 $C/beside.py $O/01_front.png -450,450,0,1480 0 k=.95 &
python3 $C/beside.py $O/02_back.png -450,450,0,1480 180 k=.95 &
python3 $C/beside.py $O/03_side_his_left.png -450,450,0,1480 90 dx=15 k=.95 &
python3 $C/beside.py $O/04_side_his_right.png -450,450,0,1480 270 dx=-15 k=.95 & wait
python3 $C/beside.py $O/05_hit_nd0.png -600,600,0,1500 0 k=.95 sprite=m440nd role=Hit frame=17 &
python3 $C/beside.py $O/06_hit_nd0_trunk.png -350,350,450,1350 0 k=1.6 sprite=m440nd role=Hit frame=17 club=0 &
python3 $C/shots.py $M $O/07_harness.png club=0 size=700x680 width=900 cols=4 on=B_Spine2 off=0,-90,0 Standing:f0:0 Standing:f0:45 Standing:f0:-45 Standing:f0:180 Hit:f17:0 Hit:f17:45 Hit:f17:-45 Hit:f17:180 &
python3 $C/shots.py $M $O/08_hips_skirt.png club=0 size=660x600 width=950 cols=4 on=B_Pelvis off=0,-110,0 Standing:f0:0 Standing:f0:180 Standing:f0:90 Standing:f0:-90 Hit:f17:0 Hit:f17:180 Hit:f17:90 Hit:f17:-90 Walking:f22:0 Walking:f22:180 Walking:f22:90 Walking:f22:-90 Walking:f50:0 Walking:f50:180 Walking:f50:-90 Walking:f50:90 & wait
python3 $C/shots.py $M $O/09_skirt_attack_sprint.png club=0 size=660x600 width=1000 cols=4 on=B_Pelvis off=0,-120,0 Attack:f57:0 Attack:f57:-45 Attack:f57:45 Attack:f57:180 Attack:f70:0 Sprint:f17:0 Sprint:f17:-90 Death:f44:-45 &
python3 $C/shots.py $M $O/10_corpse.png size=720x500 width=1700 cols=4 on=B_Spine2 Death:f46:90 Dead:0:90 Dead:0:-90 Dead:0:180 Dead:0:45:35 Dead:0:-45:35 Dead:0:180:50 Dead:0:0:60 &
python3 $C/shots.py $M $O/11_head_six_sides.png club=0 size=620x620 width=520 persp=1400 cols=4 on=B_Head off=0,0,20 col=0 Standing:f0:0 Standing:f0:45 Standing:f0:90 Standing:f0:135 Standing:f0:180 Standing:f0:-45 Standing:f0:0:-30 Standing:f0:30:35 &
python3 $C/shots.py $M $O/12_neck_behind_helmet.png club=0 size=660x600 width=620 cols=4 on=B_Neck off=0,40,40 Standing:f0:90 Standing:f0:150 Standing:f0:-150 Hit:f11:90 Hit:f11:150 Attack:f30:150 Attack:f39:150 Attack:f39:-150 Attack:f43:150 Attack:f43:-150 Attack:f64:150 Attack:f64:-150 & wait
python3 $C/beside.py $O/13_profile_chest.png -350,450,650,1480 90 dx=15 k=1.4 "hide=ArmR,PalmR,DigitR0,DigitR1,DigitR2,DigitR3,DigitR4,ArmL,PalmL,DigitL0,DigitL1,DigitL2,DigitL3,DigitL4,Bicep pelt,Bicep bone,Bicep cord,Wrap,Wrap cord,Cuff,Plate stud"
