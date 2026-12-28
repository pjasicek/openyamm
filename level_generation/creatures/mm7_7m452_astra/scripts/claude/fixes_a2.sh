#!/bin/bash
# fixes_a2.sh: STOP A beside STOP A2 for F22 to F33 of CLAUDE_FIXES.md -> review/claude/fixes/a2_*_before.jpg, _after.jpg
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; O=$P/review/claude/fixes; T=$P/work/tmp; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
one() { # name clip:frame views options
  OLD=A $PY $K/posed.py $T/f2_$1_b.png "$2" 460 4 "$3" $4 > /dev/null; $PY $K/posed.py $T/f2_$1_a.png "$2" 460 4 "$3" $4 > /dev/null
  ffmpeg -y -loglevel error -i $T/f2_$1_b.png -q:v 4 $O/a2_$1_before.jpg; ffmpeg -y -loglevel error -i $T/f2_$1_a.png -q:v 4 $O/a2_$1_after.jpg; echo $1; }
one hands Standing:0 0:12:B_L_Hand:.30,40:10:B_L_Hand:.30,0:12:B_R_Hand:.30,270:10:B_R_Hand:.30 &
one bracer Attack:12 0:12:B_R_Hand:.34,180:12:B_R_Hand:.34,270:12:B_R_Hand:.34,90:-20:B_L_Hand:.34 &
one arms Standing:0 0:3:.30:0:1.22:.62,45:3:.30:0:1.22:.62,90:3:.25:0:1.22:.62,180:3:.30:0:1.22:.62 nobill &
one wool Standing:0 0:5:.15:0:1.32:.45,150:10:.17:0:1.35:.45,0:2:0:0:.86:.55,180:2:0:0:.86:.55 nobill &
wait
one soles Standing:0 20:5:.17:0:.10:.36,90:3:.17:0:.10:.36,180:5:.17:0:.10:.36,40:-40:.17:0:.06:.36 &
one topknot Hit:16 45:5:HairTip:.4,315:5:HairTip:.4,135:5:HairTip:.4,225:5:HairTip:.4 &
one shaft Attack:29 0:4:0:-.3:1:2.4,90:4:0:-.3:1:2.4,45:-20:.1:-.45:.8:.9,270:4:0:-.3:1:2.4 colour &
one hanging_hand Walking:17 270:2:B_R_Hand:.5,225:2:B_R_Hand:.5,315:2:B_R_Hand:.5,0:2:B_R_Hand:.5 colour &
wait
