"""Paired views at the same pixel sizes used in the house switch scores."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
s6=sys.argv[1:]==['s6']
folder=P/'work'/('s6' if s6 else 's4')/'switch/mm7_m342'
out=Image.new('RGB',(1620,780),(45,51,60))
label=ImageDraw.Draw(out)
y=0
for level,n in enumerate([450,180,72],1):
    for j,view in enumerate(('front','q34','side')):
        for i,k in enumerate([level-1,level]):
            picture=Image.open(folder/f'lod{k}_{view}.png').convert('RGBA').resize((n,n),Image.Resampling.LANCZOS)
            x=540*j+270*i
            label.text((x+87,y+5),f'LOD {k}    {n} px')
            out.paste(picture,(x+(270-n)//2,y+24),picture)
    y+=n+24
out.save(P/'review'/('s6' if s6 else 'lods')/'switches.png')
