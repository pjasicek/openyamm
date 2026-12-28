"""Skin of the model against the original sprite, same places in the game: day and dungeon, front and behind; before (reviewed version), now, sprite. Prints mean colour, luma and red to blue per box, writes the boxes as a picture.
Needs review/claude/stopD/{game,before/game}/{day,back,dungeon,dungeon_back} and game/sprite_* (scripts/game.sh). -> review/claude/stopD/skin.txt, skin_boxes.png"""
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parents[1]/'review/claude/stopD'; Lu=np.array([.2126,.7152,.0722]); b=lambda x,y,w=14,h=11:(x-w,y-h,x+w,y+h)
B={'day':dict(forehead=(b(800,402,15,7),b(800,406,15,6)),chest=(b(800,495,17,15),b(800,485,15,15)),arm_R=(b(736,496),b(746,496,10,8)),arm_L=(b(868,496),b(866,496))),
 'back':dict(arm_L=(b(730,496),b(730,492)),arm_R=(b(870,496),b(870,492)),shoulder_L=(b(748,478,8,8),b(757,470,7,8)),shoulder_R=(b(852,478,8,8),b(845,470,7,8))),
 'dungeon':dict(forehead=(b(800,357,15,7),b(800,363,15,6)),chest=(b(800,450,17,15),b(800,445,15,15)),arm_R=(b(738,456),b(744,456)),arm_L=(b(864,456),b(862,452))),
 'dungeon_back':dict(arm_L=(b(736,466),b(738,456)),arm_R=(b(864,466),b(860,456)))}
o=[]; out=[]
for run in B:
    ims=[Image.open(D/f'{k}/01-close.png').convert('RGB') for k in (f'before/game/{run}',f'game/{run}',f'game/sprite_{run}')]; a=[np.asarray(i,float) for i in ims]
    for n,(m,s) in B[run].items():
        t=f'{run:13s}{n:11s}'
        for k,(im,x) in enumerate(zip(a,(m,m,s))): q=im[x[1]:x[3],x[0]:x[2]].reshape(-1,3).mean(0); t+=f'{("before","now","sprite")[k]} {q.round().astype(int).tolist()} luma {q@Lu:5.1f} R/B {q[0]/q[2]:.2f} G/R {q[1]/q[0]:.2f}   '; ImageDraw.Draw(ims[k]).rectangle(x,outline=(255,0,255))
        out.append(t)
    im=Image.new('RGB',(3*620,520)); [im.paste(i.crop((670,310,930,528)).resize((620,520),Image.LANCZOS),(j*620,0)) for j,i in enumerate(ims)]; o.append(im)
b_=Image.new('RGB',(1860,2080)); [b_.paste(i,(0,520*j)) for j,i in enumerate(o)]; b_.save(D/'skin_boxes.png'); print('\n'.join(out)); (D/'skin.txt').write_text('\n'.join(out)+'\n')
