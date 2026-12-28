"""Boards of STOP C3, reviewed version (work/before_final2) beside the candidate (work/claude/near.glb) and the original sprite. c3_boards.py  -> review/claude/stopC3/c3_*.png
Own renderer of posed.py with the textures of the GLB; head, sleeve, resting hand, lace, corpse, speed of the hands."""
import os,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]; T=P/'work/claude/tmp/c3'; T.mkdir(parents=True,exist_ok=True); D=P/'review/claude/stopC3'
H=[('front',0,0),('quarter',-42,0),('side',-90,0),('back quarter',-138,0),('back',180,0),('other side',90,0)]
PLAN=dict(head=[('Standing',0,a,e,(0,1.56,-.02),.48,n) for n,a,e in H],
 sleeve=[('Attack',13,-90,0,'B_R_Forearm',.36,'Attack 0.45 s, right, side'),('Attack',13,-30,0,'B_R_Forearm',.36,'Attack 0.45 s, right, front quarter'),('Attack',21,90,0,'B_L_Forearm',.36,'Attack 0.70 s, left, side'),('Death',18,-90,10,'B_R_Forearm',.36,'Death 0.60 s, right')],
 hand=[('Standing',9,-90,0,'B_R_Hand',.42,'Standing 0.30 s, side'),('Walking',0,-90,0,'B_R_Hand',.42,'Walking 0.00 s, side')],
 lace=[('Standing',0,180,0,(0,1.19,-.05),.42,'back'),('Standing',0,150,10,(0,1.22,-.05),.34,'back, from the left')],
 corpse=[('Dead',0,90,8,(0,.12,-1.3),.6,'side'),('Dead',0,-60,25,(0,.12,-1.3),.6,'oblique'),('Dead',0,180,35,(0,.12,-1.2),.8,'above')])
if sys.argv[1:2]==['render']:
    tag=sys.argv[2]; sys.argv=['x']; sys.path.insert(0,str(P/'scripts'))
    from posed import *
    W_={c:g.world(c)[1] for c in ('Standing','Walking','Attack','Death','Dead')}
    for k,q in PLAN.items():
        for i,(c,f,a,e,at,s,n) in enumerate(q): at=tuple(W_[c][at][f][:3,3]) if isinstance(at,str) else at; at=(at[0],at[1]-.045,at[2]) if k=='hand' else at; draw(skin(W_[c],f),a,e,at,s,460).save(T/f'{tag}_{k}_{i}.png')
    np.save(T/f'{tag}_speed.npy',np.stack([np.r_[0,norm_] for s in 'RL' for norm_ in [np.linalg.norm(np.diff(W_['Attack'][f'B_{s}_Hand'][:,:3,3],axis=0),axis=1)*30]])); sys.exit()
for tag,glb in (('before',P/'work/before_final2/mm7_m470.glb'),('now',P/'work/claude/near.glb')): subprocess.run([sys.executable,__file__,'render',tag],env={**os.environ,'MODEL':str(glb)},check=True,stdout=subprocess.DEVNULL)
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16); N=P.parent/'mm7_m470/native'
def native(n,box,flip=False):      # box in pixels of the bitmap: centre x, centre y, size
    s=Image.open(N/f'm470{n}.png').convert('RGBA'); q=Image.new('RGBA',s.size,(89,95,103,255)); q.alpha_composite(s); q=q.convert('RGB').transpose(Image.FLIP_LEFT_RIGHT) if flip else q.convert('RGB'); x,y,h=box; x=s.width-x if flip else x; return q.crop((round(x-h/2),round(y-h/2),round(x+h/2),round(y+h/2))).resize((460,460),Image.NEAREST)
def top(n):
    a=np.asarray(Image.open(N/f'm470{n}.png').convert('RGBA'))[...,3]>0; r,c=np.nonzero(a); k=r<r.min()+45; return (c[k].min()+c[k].max())/2,r.min()
px=lambda m: m/1.7425*198      # metres to sprite pixels
def board(name,rows):
    w=max(len(r) for _,r in rows)*462; im=Image.new('RGB',(w,len(rows)*486),(31,35,42)); d=ImageDraw.Draw(im)
    for j,(t,r) in enumerate(rows):
        for i,(p,n) in enumerate(r): im.paste(p,(i*462,j*486+24)); d.text((i*462+6,j*486+3),f'{t}: {n}',font=F,fill=(227,222,210))
    im.save(D/f'c3_{name}.png'); print(D/f'c3_{name}.png',im.size)
own=lambda k: [(t,[(Image.open(T/f'{u}_{k}_{i}.png'),q[-1]) for i,q in enumerate(PLAN[k])]) for t,u in (('BEFORE','before'),('NOW','now'))]
def head(n,flip=False): x,y=top(n); return native(n,(x,y+px(.20)-2,px(.48)),flip)
board('head',[('SPRITE',[(head(n,f),h[0]) for n,f,h in zip(('sa0','sa1','sa2','sa3','sa4','sa2'),(0,0,0,0,0,1),H)])]+own('head'))
board('sleeve',own('sleeve'))
a=own('hand')
def find(n,cx,cy): return native(n,(cx,cy,px(.42)))
board('hand',[('SPRITE',[(find('sa2',*map(int,os.environ.get('SA2','114,146').split(','))),'Standing, side'),(find('wg2',*map(int,os.environ.get('WG2','127,162').split(','))),'Walking, side')])]+a)
board('lace',own('lace')); board('corpse',own('corpse'))
b,n=np.load(T/'before_speed.npy'),np.load(T/'now_speed.npy'); S=2; G=ImageFont.truetype(F.path,15*S); GB=ImageFont.truetype(F.path.replace('Sans.','Sans-Bold.'),16*S); im=Image.new('RGB',(1320*S,520*S),'white'); d=ImageDraw.Draw(im); Y=lambda v:(450-v/13.5*340)*S
for k,(t,h) in enumerate((('Right hand (hit at frame 19)',19),('Left hand (second blow at frame 25)',25))):
    x=np.arange(h-6,min(h+17,b.shape[1],n.shape[1])); x0=70+k*640; X=lambda f:(x0+(f-x[0])/(x[-1]-x[0])*540)*S
    keep=[v[k][p+1]/v[k][p] for v in (b,n) for p in [int(v[k][h-6:h+2].argmax()+h-6)]]
    d.text((x0*S,14*S),t,font=GB,fill='#222222'); d.text((x0*S,38*S),f'first frame after the peak keeps {keep[0]:.0%} before, {keep[1]:.0%} now',font=G,fill='#555555')
    for v in range(0,13,3): d.line((X(x[0]),Y(v),X(x[-1]),Y(v)),fill='#e6e6e6',width=S); d.text((X(x[0])-10*S,Y(v)),str(v),font=G,fill='#555555',anchor='rm')
    d.line((X(h),Y(12),X(h),Y(0)),fill='#b5b5b5',width=S)
    for f in x[::2]: d.text((X(f),Y(0)+8*S),str(f),font=G,fill='#555555',anchor='mt')
    for v,c in ((b[k],'#eb6834'),(n[k],'#257de0')):
        q=[(X(f),Y(v[f])) for f in x]; d.line(q,fill=c,width=3*S,joint='curve'); [d.ellipse((a-4*S,e-4*S,a+4*S,e+4*S),fill=c) for a,e in q]
    for j,(l,c) in enumerate((('before','#eb6834'),('now','#257de0'))): d.line(((x0+430)*S,(84+j*22)*S,(x0+455)*S,(84+j*22)*S),fill=c,width=3*S); d.text(((x0+463)*S,(84+j*22)*S),l,font=G,fill='#333333',anchor='lm')
    d.text(((x0+270)*S,492*S),'frame (30 per second)',font=G,fill='#555555',anchor='mm')
d.text((70*S,72*S),'speed of the hand, m/s',font=G,fill='#555555'); im.resize((1320,520),Image.LANCZOS).save(D/'c3_speed.png'); print(D/'c3_speed.png')
for f in range(12,42): print(f, *(f'{v[k][f]:.2f}' for k in (0,1) for v in (b,n)))
