#!/usr/bin/env bash
# far_view.sh <out.png> : LOD2 and LOD3 of export/mm8_m428.glb enlarged, textured, without the game (30 s)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore"
for L in 2 3; do $PY $P/scripts/glbview.py $P/export/mm8_m428.glb LOD$L $P/work/tmp/l$L.png ${2:-b} Standing:0:0:4:0,0,.93:1.95 Standing:0:0:0:B_Head=0,0,-.04:.42 Standing:0:40:0:B_Head=0,0,-.04:.42 Standing:0:0:4:B_Spine=0,0,.12:.75 Standing:0:-60:4:B_Spine=0,0,.12:.75 Standing:0:180:4:0,0,.93:1.95 & done; wait
python3 -c "
from PIL import Image
a=[Image.open('$P/work/tmp/l%d.png'%k) for k in (2,3)]; o=Image.new('RGB',(a[0].width,2*a[0].height)); [o.paste(i,(0,i.height*k)) for k,i in enumerate(a)]; o.resize((o.width*5//8,o.height*5//8)).save('$1')"
