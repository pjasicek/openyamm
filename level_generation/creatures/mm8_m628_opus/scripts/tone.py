"""Colour in the game beside the original sprite and the installed model (same place, same light): tone.py <run>; mean sRGB and luma per area of the middle archer (boxes in the crop 700,270..1000,760)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]/'review/ingame'; R=[('sprite','spr2'),('mine',sys.argv[1]),('installed','inst2')]
A={'mail':((88,112,125,132),(82,120,128,142),(68,95,95,108)),'coat':((78,155,98,205),(72,160,88,205),(95,150,112,175)),'skirt':((72,235,140,262),(70,238,140,268),(75,220,95,245)),'glove':((36,190,46,240),(24,185,42,240),(40,185,56,235)),
   'breeches':((128,275,158,325),(118,265,150,320),(118,280,140,300)),'strap':((66,304,92,310),(58,298,90,306),(68,292,95,300)),'boot':((62,370,84,430),(54,372,80,435),(80,360,106,430)),'shin':((152,355,160,440),(148,385,158,435),(181,385,190,440)),'face':((98,78,118,92),(90,62,112,100),(98,55,122,85)),'bow limb':((219,70,229,140),(228,60,245,140),(188,70,200,130)),'riser':((182,240,198,280),(196,248,210,285),(200,175,206,200))}
L=lambda c:float(np.dot(c,(.2126,.7152,.0722)))
im={n:np.asarray(Image.open(P/r/'01-close.png').convert('RGB'),float)[270:760,700:1000] for n,r in R}
for k,b in A.items():
    c=[im[n][y0:y1,x0:x1].reshape(-1,3).mean(0) for (n,_),(x0,y0,x1,y1) in zip(R,b)]; print(f'{k:9}',' | '.join(f'{n} {np.round(q).astype(int).tolist()} {L(q):.0f}' for (n,_),q in zip(R,c)),f'  mine/sprite {L(c[1])/L(c[0]):.2f}')
