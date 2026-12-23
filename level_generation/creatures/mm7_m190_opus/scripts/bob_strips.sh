#!/usr/bin/env bash
# bob_strips.sh: front and side strips old / installed / candidate of the three gaits -> review/headbob/<clip>_<front|side>.png; every frame has a line at the middle of the path and one at the head's mean height
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus; export OUT=headbob/parts
film() { GLB=$2 bash $P/scripts/film.sh $1 clip=Walk2,Running,Sprint n=9 az=0:0,90:0 px=300 size=1.75 c=0,-.05,.70 | grep -v frames; }
film old $P/work/before_install/assets_source/worlds/mm7/models/mm7_m190.glb & film installed $P/work/installed/mm7_m190.glb & wait
film candidate $P/export/mm7_m190.glb
python3 - <<PY
from PIL import Image, ImageDraw, ImageFont
P='$P/review/headbob/'; px=300; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18); I={k:Image.open(P+'parts/'+k+'.png').convert('RGB') for k in('old','installed','candidate')}
for i,c in enumerate(('Walk2','Running','Sprint')):
    for j,v in enumerate(('front','side')):
        o=Image.new('RGB',(9*px,3*px))
        for r,k in enumerate(I):
            o.paste(I[k].crop((0,(2*i+j)*px,9*px,(2*i+j+1)*px)),(0,r*px)); d=ImageDraw.Draw(o)
            for n in range(9): d.line((n*px+px//2,r*px,n*px+px//2,r*px+px),fill=(230,40,40))
            y=r*px+px/2-(1.04-.70)*px/1.75; d.line((0,y,9*px,y),fill=(40,80,230)); d.text((6,r*px+4),f'{c} {v}: {k}',fill=(0,0,0),font=f)
        o.save(P+f'{c}_{v}.png'); print(P+f'{c}_{v}.png')
PY
