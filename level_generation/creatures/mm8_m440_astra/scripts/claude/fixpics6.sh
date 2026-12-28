#!/usr/bin/env bash
# Before and after pictures of the round for C1 (F48 and later): the reviewed state (work/before_c1, its own mesh and clips) and the present one, same view. Also in review/claude/fixes/.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; O=$P/review/claude/fixes; T=$P/work/d/fix; mkdir -p $T; export OMP_NUM_THREADS=2
pair() { n=$1; shift; python3 $P/work/before_c1/scripts/claude/shots.py $P/work/before_c1/c/M440.npz $T/${n}_before.png "$@" & python3 $P/scripts/claude/shots.py $P/work/c/M440.npz $T/${n}_after.png "$@" & wait; for k in before after; do convert $T/${n}_$k.png -quality 82 $O/${n}_$k.jpg; done; }
pair F48 size=520x480 width=560 cols=2 on=B_Head club=0 Standing:f0:90 Standing:f0:45
pair F49 size=520x480 width=900 cols=2 on=B_Spine2 off=0,60,0 club=0 Standing:f0:90 Standing:f0:55
pair F50 size=520x480 width=520 cols=2 on=B_Head club=0 Standing:f0:0 Standing:f0:80
pair F51 size=520x480 width=1050 cols=2 on=B_Spine2 off=0,-60,0 club=0 Standing:f0:0 Standing:f0:90
pair F52 size=520x480 width=900 cols=2 on=B_Pelvis off=0,-60,0 club=0 Standing:f0:180 Standing:f0:90
pair F53 size=520x480 width=460 cols=2 on=B_R_Forearm off=0,-60,60 club=0 Standing:f0:0 Standing:f0:80
pair F54 size=520x480 width=560 cols=2 on=B_L_UpperArm off=-60,40,60 club=0 Standing:f0:0 Standing:f0:-50
pair F55 size=520x480 width=1000 cols=2 on=B_Pelvis off=0,-60,0 club=0 Attack:f57:0 Walking:f22:0
pair F57 size=520x480 width=900 cols=2 on=B_Spine2 off=0,0,0 club=0 Attack:f34:45 Dead:0:-45:35
pair F58 size=520x480 width=900 cols=2 on=B_Neck off=0,0,0 club=0 Dead:0:90 Dead:0:180:50
pair F59 size=520x480 width=2100 cols=2 off=0,50,0 Hit:f12:0 Hit:f12:90
pair F60 size=520x480 width=2500 cols=2 off=0,250,0 Attack:f36:0 Attack:f36:90
pair F61 size=520x480 width=2500 cols=2 off=0,100,0 Attack:f70:0 Attack:f70:90
pair F62 size=520x480 width=2100 cols=2 off=0,50,0 Sprint:f10:0 Sprint:f28:0
pair F63 size=520x480 width=520 cols=2 on=B_L_Foot off=0,0,60 club=0 Standing:f0:0 Standing:f0:-70
pair F64 size=520x480 width=800 cols=2 on=B_Pelvis off=0,-60,0 club=0 Walking:f50:0:10 Attack:f57:0:15
