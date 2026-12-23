#!/usr/bin/env bash
# layers.sh <glb> <out.png>: LOD0, LOD2 and LOD3 in eight bent poses (attack, fall, hit, run, walk): does the underskirt come through the overskirt? About 2 min
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus
for l in 0 2 3; do $P/../claude_shared/gltf_venv/bin/python -W ignore $P/scripts/glbview.py $1 LOD$l $P/work/tmp/q$l.png b Attack:13:-60:15:B_Pelvis=0,0,-.35:1.5 Attack:17:0:5:B_Pelvis=0,0,-.35:1.5 Attack:19:-60:15:B_Pelvis=0,0,-.35:1.5 Death:9:0:5:B_Pelvis=0,0,-.35:1.5 Death:12:60:15:B_Pelvis=0,0,-.35:1.5 Hit:8:0:5:B_Pelvis=0,0,-.35:1.5 Running:11:-60:15:B_Pelvis=0,0,-.35:1.5 Walk2:8:180:5:B_Pelvis=0,0,-.35:1.5 & done; wait
python3 -c "
from PIL import Image
a=[Image.open('$P/work/tmp/q%d.png'%i) for i in (0,2,3)]; w,h=a[0].size; o=Image.new('RGB',(w,h*3)); [o.paste(x,(0,h*i)) for i,x in enumerate(a)]; o.resize((w*4//10,h*12//10)).save('$2')"
