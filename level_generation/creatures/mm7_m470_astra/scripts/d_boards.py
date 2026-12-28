"""Boards of STOP D: reviewed version (work/before_final3) beside the candidate (work/claude/near.glb), sprites where they help. d_boards.py [names]  -> review/claude/stopD/d_*.png
Own renderer of posed.py with the textures of the GLB."""
import os,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]; T=P/'work/claude/tmp/d'; T.mkdir(parents=True,exist_ok=True); D=P/'review/claude/stopD'; S=460
MANE=[('Fidget',f) for f in (22,28,34,39)]+[('Attack',f) for f in (9,11,13)]+[('Attack',f) for f in (24,27,30,33)]
ELBOW=[('Attack',14,'R'),('Death',18,'R'),('Fidget',30,'R'),('Fidget',50,'R'),('Sprint',6,'R'),('Attack',18,'L'),('Fidget',44,'L'),('Hit',4,'L')]
PLAN=dict(
 mane_fidget=[(c,f,a,0,('B_Neck',0,.03,-.06),.54,f'{c} f{f}, {n}') for a,n in ((90,'his left'),(-90,'his right')) for c,f in MANE[:4]],
 mane_attack=[(c,f,a,0,('B_Neck',0,.03,-.06),.54,f'{c} f{f}, {n}') for a,n in ((90,'his left'),(-90,'his right')) for c,f in MANE[4:]],
 mane_back=[(c,f,q,e,('B_Neck',0,-.06,-.08),.42,f'{c} f{f}, {n}') for c,f,q,e,n in (('Attack',11,180,15,'behind'),('Attack',24,180,15,'behind'),('Attack',28,150,20,'behind left'),('Fidget',30,180,15,'behind'))],
 hand=[('Standing',0,0,0,('B_L_Hand',0,-.06,0),.42,'Standing 0.00 s, front'),('Standing',0,-90,0,('B_R_Hand',0,-.05,0),.42,'Standing 0.00 s, side'),('Walking',0,0,0,('B_R_Hand',0,-.05,0),.42,'Walking 0.00 s, hanging hand, front'),('Walking',0,-90,0,('B_R_Hand',0,-.05,0),.42,'Walking 0.00 s, side')],
 elbow=[(c,f,'fold',0,('B_'+s+'_Forearm',0,0,0),.34,f'{c} f{f} {s}') for c,f,s in ELBOW],
 strap=[('Standing',9,90,0,(.1,1.44,-.04),.2,'Standing 0.30 s, left, side'),('Standing',9,140,25,(.1,1.44,-.05),.2,'left, from behind'),('Standing',9,-60,30,(-.1,1.46,0),.2,'right, from the front'),('Attack',26,90,0,('B_L_UpperArm',-.08,.05,0),.26,'Attack 0.867 s, side')],
 lace=[('Standing',9,0,0,(0,1.24,.1),.24,'Standing 0.30 s, front'),('Standing',9,40,5,(0,1.25,.1),.24,'from his left'),('Hit',6,30,5,('B_Spine2',0,-.02,0),.3,'Hit 0.20 s'),('Hit',4,-30,0,('B_Spine2',0,-.02,0),.3,'Hit 0.13 s')],
 flanks=[('Standing',45,0,0,(.0,1.16,0),.42,'Standing 1.50 s, front'),('Standing',45,180,0,(.0,1.16,0),.42,'back'),('Standing',45,60,0,(.12,1.17,0),.22,'left flank'),('Standing',45,-60,0,(-.12,1.17,0),.22,'right flank')],
 paint=[('Standing',0,95,0,(.05,1.52,-.06),.24,'behind the left ear'),('Attack',26,95,0,('B_Head',0,-.05,-.06),.3,'Attack 0.867 s'),('Death',16,0,0,('B_R_Foot',0,.02,0),.34,'right sole, Death 0.53 s'),('Death',16,0,0,('B_L_Foot',0,.02,0),.34,'left sole, Death 0.53 s'),('Standing',9,-60,0,('B_L_Forearm',0,-.12,0),.32,'inside of the left cuff'),('Standing',9,-20,0,('B_L_Forearm',0,-.12,0),.32,'left cuff, front')],
 wrist=[('Standing',9,0,0,('B_L_Hand',0,.06,0),.3,'left, front'),('Standing',9,90,0,('B_L_Hand',0,.06,0),.3,'left, side'),('Attack',19,-90,0,('B_R_Hand',0,0,0),.3,'right, Attack 0.63 s')],
 corpse_mane=[('Dead',0,90,8,(0,.10,-1.3),.6,'his left'),('Dead',0,-90,8,(0,.10,-1.3),.6,'his right'),('Dead',0,-60,25,(0,.12,-1.3),.6,'oblique'),('Dead',0,180,35,(0,.12,-1.2),.8,'above')],
 eyes=[('Standing',0,0,-35,(0,1.575,.1),.2,'from below'),('Standing',0,0,0,(0,1.575,.1),.2,'level')])
FALL=[20,21,22,23,24,25,26,28,30,34,38,42]
if sys.argv[1:2]==['render']:
    tag,only=sys.argv[2],sys.argv[3].split(','); sys.argv=['x']; sys.path.insert(0,str(P/'scripts'))
    from posed import *
    from PIL import Image,ImageDraw,ImageFont
    W_={c:g.world(c)[1] for c in ('Standing','Walking','Attack','Death','Dead','Fidget','Hit','Sprint')}; F0=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
    for k in only:
        if k in ('corpse','fall'): continue
        for i,(c,fr,a,e,at,s,n) in enumerate(PLAN[k]):
            w=W_[c]
            if a=='fold':
                b=at[0]; o,u,h=(w[q][fr][:3,3] for q in (b,b.replace('Forearm','UpperArm'),b.replace('Forearm','Hand'))); d=unit(h-o)+unit(u-o); a=np.degrees(np.arctan2(d[0],d[2])); e=float(np.clip(np.degrees(np.arcsin(d[1]/np.linalg.norm(d))),-60,60))
            if isinstance(at[0],str): at=tuple(w[at[0]][fr][:3,3]+A(at[1:],float))
            x=skin(w,fr)
            if k=='elbow': hide=np.char.startswith(dom,'B_Head')|np.char.startswith(dom,'Hair')|np.char.startswith(dom,'B_Jaw')|np.char.startswith(dom,'B_Neck'); x=x.copy(); x[hide]=w['B_Spine1'][fr][:3,3]        # the head stands before the elbow
            draw(x,a,e,at,s,S).save(T/f'{tag}_{k}_{i}.png')
    if 'corpse' in only or 'fall' in only:
        from floor_gate import heights,load
        data=load(g); x=skin(W_['Dead'],0); im=Image.new('RGB',(1840,560),(89,95,103)); q=draw(x,90,0,(0,.42,-.42),2.0,1840); im.paste(q.crop((0,840,1840,1400)),(0,0)); d=ImageDraw.Draw(im); y0=920+.42/2.0*1840-840; d.line((0,y0,1840,y0),fill=(255,190,60)); h=heights(g,'Dead',data)
        for j,(n,t) in enumerate((('heel_L','left heel'),('heel_R','right heel'),('pelvis','pelvis'),('hand_L','left hand'),('hand_R','right hand'),('back','upper back'),('hair','hair'),('head','head'))): v=h[n][0]; d.text((40+j%4*450,y0+16+j//4*30),f'{t}  {v:.1f} mm over the floor',font=F0,fill=(255,255,255) if v<=6 or n=='head' else (255,150,130))
        im.save(T/f'{tag}_corpse_0.png')
        for i,fr in enumerate(FALL): draw(skin(W_['Death'],fr),90,2,(0,.36,-.42),1.95,920).crop((0,330,920,700)).resize((640,257)).save(T/f'{tag}_fall_{i}.png')
    sys.exit()
ALL=['corpse','fall']+list(PLAN); only=sys.argv[1:] or ALL
for tag,glb in (('before',P/'work/before_final3/mm7_m470.glb'),('now',P/'work/claude/near.glb')):
    if tag=='before' and os.environ.get('KEEP') and all(list(T.glob(f'before_{k}_*.png')) for k in only): continue
    subprocess.run([sys.executable,__file__,'render',tag,','.join(only)],env={**os.environ,'MODEL':str(glb)},check=True,stdout=subprocess.DEVNULL)
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16); N=P.parent/'mm7_m470/native'; px=lambda m: m/1.7425*198
def native(n,cx,cy,h):
    s=Image.open(N/f'm470{n}.png').convert('RGBA'); q=Image.new('RGBA',s.size,(89,95,103,255)); q.alpha_composite(s); return q.convert('RGB').crop((round(cx-h/2),round(cy-h/2),round(cx+h/2),round(cy+h/2))).resize((S,S),Image.NEAREST)
def board(name,rows,cw=S,ch=S,wrap=0):
    if wrap: rows=[(t,r[k:k+wrap]) for k in range(0,max(len(r) for _,r in rows),wrap) for t,r in rows if r[k:k+wrap]]
    w=max(len(r) for _,r in rows)*(cw+2); im=Image.new('RGB',(w,len(rows)*(ch+26)),(31,35,42)); d=ImageDraw.Draw(im)
    for j,(t,r) in enumerate(rows):
        for i,(p,n) in enumerate(r): im.paste(p,(i*(cw+2),j*(ch+26)+24)); d.text((i*(cw+2)+6,j*(ch+26)+3),f'{t}: {n}',font=F,fill=(227,222,210))
    im.save(D/f'd_{name}.png'); print(D/f'd_{name}.png',im.size)
own=lambda k: [(t,[(Image.open(T/f'{u}_{k}_{i}.png'),q[-1]) for i,q in enumerate(PLAN[k])]) for t,u in (('BEFORE','before'),('NOW','now'))]
for k in only:
    if k=='corpse':
        s=Image.open(N/'m470dd0.png').convert('RGBA'); s=s.crop((73,192,233,255)); q=Image.new('RGBA',s.size,(89,95,103,255)); q.alpha_composite(s); r=min(1840/s.width,560/s.height); q=q.convert('RGB').resize((round(s.width*r),round(s.height*r)),Image.NEAREST); pad=Image.new('RGB',(1840,560),(89,95,103)); pad.paste(q,((1840-q.width)//2,(560-q.height)//2)); board(k,[('SPRITE',[(pad,'m470dd0')]),('BEFORE',[(Image.open(T/'before_corpse_0.png'),'Dead, from his left; orange = floor')]),('NOW',[(Image.open(T/'now_corpse_0.png'),'Dead, from his left; orange = floor')])],1840,560)
    elif k=='fall': board(k,[(t,[(Image.open(T/f'{u}_fall_{i}.png'),f'Death f{f}') for i,f in enumerate(FALL)]) for t,u in (('BEFORE','before'),('NOW','now'))],640,257,4)
    elif k=='hand':
        o=lambda e,d: tuple(map(int,os.environ.get(e,d).split(','))); board(k,[('SPRITE',[(native('sa0',*o('SA0','165,152'),px(.42)),'Standing, front'),(native('sa2',*o('SA2','112,152'),px(.42)),'Standing, side'),(native('wg0',*o('WG0','96,172'),px(.42)),'Walking, front'),(native('wg2',*o('WG2','129,171'),px(.42)),'Walking, side')])]+own(k))
    else: board(k,own(k),wrap=4)
