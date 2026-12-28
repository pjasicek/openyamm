"""gamelum.py <run>: median colour of matching areas, model beside original sprite, in the pictures of game.py (areas set by hand for 1600x900, once per map)"""
import sys,glob
import numpy as np
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1];r=sys.argv[1];L=np.array([.2126,.7152,.0722]);B=dict(
 front=dict(skull=((1155,398,22,14),(1147,392,16,14)),skirtA=((1150,700,40,70),(1140,700,30,70)),skirtB=((800,720,40,70),(800,700,40,70)),skirtC=((455,700,40,70),(450,700,30,70)),torsoA=((1150,505,25,25),(1145,500,25,25)),torsoB=((800,505,25,25),(800,500,25,25)),torsoC=((445,505,25,25),(445,500,25,25)),forehead=((800,385,18,10),(800,385,14,10))),
 behind=dict(hair=((800,480,25,40),(800,480,25,40)),skirtA=((450,740,30,60),(450,740,30,60)),skirtB=((800,740,40,60),(800,740,40,60)),skirtC=((1150,740,30,60),(1130,740,25,60)),backB=((800,590,30,20),(800,580,30,20))))
for v,D in B.items():
    I=[np.asarray(Image.open(glob.glob(str(P/f'review/claude/stopB/game/{r}/*-{v}_{k}.png'))[0]).convert('RGB'),float) for k in('model','sprite')]
    for n,b in D.items():
        dy=-35 if r.startswith('dungeon') else 0;c=[a[y_+dy-h:y_+dy+h,x-w:x+w].reshape(-1,3) for a,(x,y_,w,h) in zip(I,b)];m=[np.median(q,0) for q in c];l=[q@L for q in c];print(f'{v:7s}{n:9s} model {m[0].round().astype(int)} sd {l[0].std():4.1f}   sprite {m[1].round().astype(int)} sd {l[1].std():4.1f}   ratio {np.median(l[0])/np.median(l[1]):.2f}')
