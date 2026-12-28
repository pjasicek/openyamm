"""Hair A from behind and the eyes in the game: reviewed version, candidate, original sprite. hair_eyes.py  -> review/claude/stopD/hair_eyes.png and .txt (needs the runs of game.sh)"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
D=Path(__file__).resolve().parents[1]/'review/claude/stopD'; im=Image.new('RGB',(1500,755),(31,35,42)); d=ImageDraw.Draw(im); out=[]
for c,(n,p) in enumerate((('BEFORE','before/game/'),('NOW','game/'),('SPRITE','game/sprite_'))):
    q=Image.open(D/(p+'back/01-close.png')).convert('RGB').crop((0,330,420,750)); im.paste(q.resize((500,500),Image.LANCZOS),(c*500,0)); d.text((c*500+5,5),n+' hair A by day',fill='yellow')
    b=np.asarray(q).astype(int); m=(b[...,0]-b[...,2]>25)&(b[...,0]>60); out.append(f'{n:7s} hair A from behind by day, median RGB {np.median(b[m],axis=0).round().astype(int).tolist()} of {m.sum()} pixels')
    for i,run in enumerate(('day','dungeon')):
        f=Image.open(D/(p+run+'/01-close.png')).convert('RGB').crop((740,360,860,480)); b=np.asarray(f).astype(int); m=(b[...,0]>b[...,2]*2+20)&(b[...,1]>b[...,2]*2+20); out.append(f'{n:7s} eyes {run}, 80th percentile RGB {np.percentile(b[m],80,axis=0).round().astype(int).tolist()} of {m.sum()} pixels'); im.paste(f.resize((250,250),Image.NEAREST),(c*500+i*250,505)); d.text((c*500+i*250+5,509),run,fill='yellow')
im.save(D/'hair_eyes.png'); (D/'hair_eyes.txt').write_text('\n'.join(out)+'\n'); print('\n'.join(out))
