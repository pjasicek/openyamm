#!/bin/bash
# fixes.sh: one before and one after picture per fault for CLAUDE_FIXES.md, as small JPEGs in review/claude/fixes
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; O=$P/review/claude/fixes; T=$P/work/tmp; mkdir -p $O; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
one() { # name clip:frame cell cols views options
  OLD=1 $PY $K/posed.py $T/fx_$1_b.png "$2" $3 $4 "$5" $6 > /dev/null; $PY $K/posed.py $T/fx_$1_a.png "$2" $3 $4 "$5" $6 > /dev/null
  ffmpeg -y -loglevel error -i $T/fx_$1_b.png -q:v 4 $O/$1_before.jpg; ffmpeg -y -loglevel error -i $T/fx_$1_a.png -q:v 4 $O/$1_after.jpg; unlink $T/fx_$1_b.png; unlink $T/fx_$1_a.png; echo $1; }
one attack_windup Attack:15 460 4 0:4:0:0:1:2.6,45:6:0:0:1:2.6,270:4:0:0:1:2.6,0:75:0:0:1:2.6 colour &
one attack_hit Attack:24 460 4 0:4:0:-.3:1:2.9,45:6:0:-.3:1:2.9,270:4:0:-.3:1:2.9,0:75:0:-.3:1:2.9 colour &
one attack_recover Attack:30 460 4 0:4:0:-.3:1:2.9,45:6:0:-.3:1:2.9,270:4:0:-.3:1:2.9,0:75:0:-.3:1:2.9 colour &
one face_in_blow Attack:21 460 3 0:0:B_Head:.8,315:5:B_Head:.8,45:5:B_Head:.8 colour &
wait
one hands Standing:0 460 4 0:15:B_L_Hand:.30,40:10:B_L_Hand:.30,330:10:B_R_Hand:.30,270:10:B_R_Hand:.30 &
one free_hand Walking:2 460 4 0:5:B_R_Hand:.34,270:5:B_R_Hand:.34,315:5:B_R_Hand:.34,90:5:0:0:1:2.2 &
one head Standing:0 460 5 0:0:B_Head:.46,45:5:B_Head:.46,90:0:B_Head:.46,135:5:B_Head:.46,180:0:B_Head:.46 &
one ear Standing:0 460 3 90:0:B_Head:.26,60:10:B_Head:.26,130:5:B_Head:.26 &
wait
one fleece Standing:0 460 4 0:5:.12:0:1.32:.55,90:5:0:0:1.32:.55,180:5:.12:0:1.32:.55,45:5:0:0:.8:.7 &
one belt Standing:0 460 4 0:5:0:0:.98:.5,90:5:0:0:.98:.5,180:5:0:0:.98:.5,0:70:0:0:.98:.6 nobill &
one bracer Standing:0 460 3 0:15:B_L_Hand:.26,60:20:B_L_Hand:.26,300:10:B_R_Hand:.26 &
one boots Standing:0 460 4 0:5:0:0:.25:.65,90:5:0:0:.25:.65,180:5:0:0:.25:.65,0:50:0:0:.4:.65 &
wait
one skirt_back Standing:0 460 4 0:2:0:0:.86:.62,90:2:0:0:.86:.62,180:2:0:0:.86:.62,30:-35:0:0:.86:.62 colour &
one billhook Standing:0 460 4 0:5:-.42:-.25:1.18:.75,180:5:-.42:-.25:1.18:.75,60:15:-.42:-.25:1.18:.75,300:-15:-.42:-.25:1.18:.75 &
one fidget Fidget:55 460 4 0:4:0:0:1:2.2,45:4:0:0:1:2.2,315:4:0:0:1:2.2,0:5:0:-.2:1.25:.8 colour &
one hit Hit:7 460 4 0:4:0:0:1:2.4,90:4:0:0:1:2.4,270:4:0:0:1:2.4,0:5:B_R_Hand:.36 colour &
wait
one death Death:14 460 3 0:4:0:0:.7:2.6,90:4:0:0:.7:2.6,300:30:0:0:.7:2.6 colour &
one corpse Dead:0 460 3 90:25:0:.6:.2:2.2,270:25:0:.6:.2:2.2,0:70:0:.6:.2:2.2 colour &
one lock Hit:5 460 2 90:4:B_Head:.8,270:4:B_Head:.8 &
one cloth_lunge Attack:26 460 3 0:4:.05:-.15:.85:.8,40:8:.05:-.15:.85:.8,90:4:.05:-.15:.85:.8 "colour nobill" &
one arm_length Walking:17 560 1 270:2:0:0:.95:1.9 colour &
one jog Jog:0 460 4 0:4:0:0:1:2.2,90:4:0:0:1:2.2,270:4:0:0:1:2.2,45:6:0:0:1:2.2 colour &
wait; du -sh $O
