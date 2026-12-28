#!/bin/bash
# the head: detailed (head.py), game mesh (headlow.py), pictures of both
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; W=$P/scripts/claude; K="INFO|DEBUG|^$|quit|Blender 5|Read blend|Saved"
python3 $W/torso.py
bash $W/bl.sh 6 head.py 2>&1 | grep -v -E "$K" | cut -c1-300 | tail -8
bash $W/bl.sh 6 headlow.py 2>&1 | grep -v -E "$K" | cut -c1-400 | tail -14
for h in h l; do python3 $W/partview.py head_parts.npz $P/work/tmp/h_$h.png $h 470 0,90,1000 0:0,35:0,90:0,180:0,-35:0,0:-25,20:30,145:5 640; done
