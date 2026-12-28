"""Tomb at 5 m: brightness of skull, bare arm and bow against the wall beside them, all three tiers, sprite | mine (picks the brightest quarter of a small box round the part)"""
import numpy as np
from PIL import Image
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/review/ingame/'; L=np.array([.2126,.7152,.0722])
B={'C':dict(skull=(485,420,530,470),arm=(550,530,590,560),bow=(590,400,615,510),wall=(420,500,440,600)),'B':dict(skull=(785,350,830,410),arm=(840,490,890,520),bow=(910,320,950,500),wall=(960,560,1000,640)),'A':dict(skull=(1085,350,1135,410),arm=(1140,490,1190,520),bow=(1210,320,1240,500),wall=(1290,400,1340,560))}
for r in ('sprdark2','dark7'):
    a=np.asarray(Image.open(P+r+'/01-close.png').convert('RGB')).astype(float)@L
    for t,q in B.items(): v={k:a[y0:y1,x0:x1].ravel() for k,(x0,y0,x1,y1) in q.items()}; w=v['wall'].mean(); print(r,'tier',t,'wall %.0f'%w,*['%s %.1fx'%(k,np.sort(v[k])[-len(v[k])//4:].mean()/w) for k in ('skull','arm','bow')])
