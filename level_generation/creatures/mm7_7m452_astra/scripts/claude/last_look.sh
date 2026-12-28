#!/bin/bash
# last_look.sh <out prefix>: the places of the review in clay colours
K=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/claude; PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; T=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/work/tmp; i=0
while read c v; do i=$((i+1)); $PY $K/posed.py $T/$1_$i.png $c 440 4 $v colour > /dev/null & done <<'L'
Walking:8 0:5:B_R_Forearm:.42,-60:5:B_R_Forearm:.42,0:5:B_L_Forearm:.42,60:5:B_L_Forearm:.42
Walking:16 0:4:0:0:.98:1.9,-90:4:0:0:.98:1.9,0:4:0:0:1.2:.8,180:4:0:0:1.2:.8
Attack:11 150:10:B_R_Forearm:.45,-150:10:B_R_Forearm:.45,150:10:B_L_Forearm:.45,60:10:B_L_Forearm:.45
Attack:18 80:0:B_L_Forearm:.42,0:20:B_R_UpperArm:.45,-40:10:B_R_Forearm:.42,0:0:B_L_Forearm:.42
Attack:24 0:10:B_L_Forearm:.42,0:20:B_R_UpperArm:.45,60:10:B_L_Forearm:.42,-60:10:B_R_Forearm:.42
Standing:0 0:4:0:0:.98:1.9,0:0:0:0:1.15:.6,-40:5:B_R_Forearm:.42,40:5:B_L_Forearm:.42
L
wait
$PY - <<P
from PIL import Image
I=[Image.open('$T/$1_%d.png'%k) for k in range(1,7)]; w=max(i.width for i in I)
for n,q in (('a',I[:3]),('b',I[3:])):
    o=Image.new('RGB',(w,sum(i.height for i in q))); y=0
    for i in q: o.paste(i,(0,y)); y+=i.height
    o.save('$T/$1_'+n+'.png'); print(o.size)
P
