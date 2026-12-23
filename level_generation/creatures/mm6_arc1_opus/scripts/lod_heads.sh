#!/usr/bin/env bash
# lod_heads.sh <glb> <out.png>: the head on LOD1, 2, 3 (rows) from the front, both obliques and the back
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; cd $P; j=(); for l in 1 2 3; do j+=("view.py $1 $P/work/tmp/lh$l.png a lod=$l cols=5 res=640 Standing:0:0/0:@B_Head+0,-.03,.05:.40 Standing:0:-60/5:@B_Head+0,-.03,.05:.40 Standing:0:40/0:@B_Head+0,-.03,.05:.40 Standing:0:180/5:@B_Head+0,-.03,.05:.40 Attack:25:0/-15:@B_Head+0,-.03,.05:.40" --); done
bash scripts/bl.sh "${j[@]:0:${#j[@]}-1}" | grep -E "rror|> [1-9]"; python3 -c "
from PIL import Image
o=Image.new('RGB',(2200,1320)); [o.paste(Image.open(f'work/tmp/lh{l}.png').convert('RGB').resize((2200,440)),(0,440*(l-1))) for l in (1,2,3)]; o.save('$2')"
