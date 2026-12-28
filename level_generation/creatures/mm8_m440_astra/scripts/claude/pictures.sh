#!/usr/bin/env bash
# STOP A pictures from the current work/c and export/c. Results in review/claude/.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; C=$P/scripts/claude; O=$P/review/claude; M=$P/work/c/M440.npz; export OMP_NUM_THREADS=3
python3 $C/posed.py $M $O/sprite_model_overlay.png
python3 $C/thick.py $O/thickness.png > $O/thickness.txt
python3 $C/shots.py $M $O/body_grey.png size=640x860 width=1500 cols=5 off=0,60,0 col=0 Standing:f0:0 Standing:f0:45 Standing:f0:90 Standing:f0:180 Standing:f0:-90
python3 $C/shots.py $M $O/head_1m_grey.png size=620x620 width=560 persp=1000 cols=4 on=B_Head off=0,0,20 col=0 club=0 Standing:f0:0 Standing:f0:40 Standing:f0:90 Standing:f0:150
python3 $C/shots.py $M $O/hands_grey.png size=520x520 width=420 cols=4 on=B_R_Hand col=0 Standing:f0:0 Standing:f0:70 Standing:f0:180 Attack:f30:20
python3 $C/turns.py $O/head_turns.png Standing:0 Walking:24 Attack:30 Attack:64 Fidget:76 Hit:16
python3 $C/gear.py 1 | head -1
python3 $C/detailed.py
python3 $C/before_after.py
J=""; for i in 0 8 16 24 32 40 44 48 50 52 54 56 57 58 60 62 64 70 76 82 88 92 94 95; do J="$J Attack:f$i:0:9"; done
python3 $C/shots.py $M $O/attack/player_eye.png size=430x430 width=2820 persp=2400 cols=6 off=0,250,-100 $J
# film of the blow: side and the player's eye, three times at game speed, then once at a fifth
F=$P/work/film/blow; mkdir -p $F
python3 $C/movie.py $M $F $O/attack/attack.mp4
