"""Pictures for STOP B (painted model): stop_b_boards.py <where: work/lod or ready> [01 02 ...] -> review/claude/stop_b2/. One light and camera for all models (other.py)."""
import sys
from other import *
from PIL import ImageDraw
W_=sys.argv[1]; todo=sys.argv[2:]; O=P/'review/claude/stop_b2'; O.mkdir(exist_ok=True); M6=SRC/'mm6/models'; ATT={'mm6_natm':{'Spear':'mm6_natm_spear_opus','Buckler':'mm6_natm_buckler_opus'},'mm6_dwa1':{'Axe':'mm6_dwa1_axe_opus'},'mm6_bar1':{},'mm6_arc1':{}}
mem={}
def model(n):
    if n not in mem: mem[n]=(natf(W_) if n=='natf' else Other(M6/f'{n}.glb',{k:M6/f'{v}.glb' for k,v in ATT[n].items()})).load('Standing')
    return mem[n]
def board(I,c,f,lab,bar=22):
    w,h=I[0].size; o=Image.new('RGB',(c*w,((len(I)+c-1)//c)*(h+bar)),(24,26,30)); d=ImageDraw.Draw(o)
    for k,(i,t) in enumerate(zip(I,lab)): x,y=k%c*w,k//c*(h+bar); o.paste(i,(x,y)); d.text((x+6,y+h+5),t,fill=(255,220,120))
    o.save(O/f); print(f,flush=True)
do=lambda k: not todo or k in todo
NV=P.parent/'mm6_natf/native_variants'
def sprite(name,pal,h,W,res,top):
    im=Image.open(NV/f'natf{name}_{pal}.png').convert('RGBA'); a=np.array(im)[...,3]>0; r=np.flatnonzero(a.any(1)); c=np.flatnonzero(a.any(0)); im=im.crop((c[0],r[0],c[-1]+1,r[-1]+1)); k=h/im.height; im=im.resize((round(im.width*k),round(h)),Image.NEAREST); o=Image.new('RGB',(W,res),(51,56,64)); o.paste(im,((W-im.width)//2,int(top)),im); return o
AZ=[(0,'front'),(-35,'-35'),(-90,'right side'),(-145,'-145'),(180,'back'),(145,'145'),(90,'left side'),(35,'35')]
m=model('natf'); top=max(v[:,2].max() for v,*_ in m.rows(0,1)[:2])
if do('01'): board([m.render(0,a,0,(0,-.02,1.53),.42,620,1,2,1.0,1) for a,_ in AZ],4,'01_head_eight_sides_1m.png',[f'{t} deg, 1 m' for _,t in AZ])
if do('02'):
    I=[]; size=2.0; res=1000; W=600
    for i in range(5): I.append(sprite(f'sta{i}',796,top*res/size,W,res,res/2-(top-.9)*res/size))
    for i in range(5): I.append(m.render(0,-45*i,0,(0,0,.9),size,res,W/res,2,0,1))
    board(I,5,'02_five_views_beside_original.png',['original '+t for t in ('front','45','right','135','back')]+['model '+t for t in ('front','45','right','135','back')])
if do('03'):
    I=[]; L=[]
    for n in ('natf','mm6_natm'):
        for a,at,s,t in ((0,(0,0,.86),1.9,'front'),(180,(0,0,.86),1.9,'back'),(-40,(0,-.05,1.25),.72,'chest'),(90,(.1,-.1,1.),1.05,'shield'),(-160,(0,0,1.25),.62,'feathers')): I.append(model(n).render(0,a,0,at,s,720,.84,2,0,1)); L.append(f'{n} {t}')
    board(I,5,'03_beside_mm6_natm.png',L)
if do('04'):
    I=[]; L=[]; N=('natf','mm6_bar1','mm6_arc1')
    for n in N:
        q=model(n); t=max(v[:,2].max() for v,*_ in q.rows(0,1)[:2]); hp=q.s.point('B_Head',0) if 'B_Head' in q.s.B else np.array([0,0,t-.13])
        I.append(q.render(0,0,0,(0,0,t/2),t*1.08,760,.62,2,0,1)); L.append(n)
        for a in (0,-40): I.append(q.render(0,a,0,(hp[0],hp[1]-.03,hp[2]+.075),.36,760,.82,2,1.,1)); L.append(f'{n} head, 1 m, {a}')
    w=max(i.width for i in I); J=[]
    for i in I: o=Image.new('RGB',(w,760),(51,56,64)); o.paste(i,((w-i.width)//2,0)); J.append(o)
    board(J,3,'04_beside_accepted_women.png',L)
if do('05'):
    q=m.s; f=model('mm6_dwa1'); fa=q.point('B_R_Forearm',0); hd=q.point('B_R_Hand',0); hl=q.point('B_L_Hand',0); sh=q.point('B_R_UpperArm',0); I=[]; L=[]
    for t,a,e,at in (('skin of the belly',-20,0,(0,-.08,1.13)),('skin, hand and forearm',-60,5,tuple(hd+[0,-.02,-.07])),('skin, knee',-10,0,(-.13,-.05,.50)),('skin, foot',-30,25,(-.17,-.08,.06)),('feathers, shoulder',-70,8,tuple(sh+[0,0,-.03])),('feathers, forearm',150,5,tuple((fa+hd)/2)),('fur, hip',0,0,(0,-.12,.86)),('fur, back',180,0,(0,.1,.88)),('woven cloth, loin',0,0,(0,-.12,.55)),('hide, breast piece',-15,5,(0,-.12,1.28)),('gold and bone rods',0,8,(0,-.08,1.36)),('cords, thigh',-60,0,(-.15,-.03,.80)),('blade, upper end',-90,0,tuple(fa+[-.08,0,-.12])),('shield, outside',90,0,(.45,-.2,1.05)),('shield, inside and grip',-30,8,tuple(hl)),('hair',150,8,(0,.05,1.56))): I.append(m.render(0,a,e,at,.30,560,1,2,1.,1)); L.append('natf: '+t+', 1 m')
    t=f.s.point('B_R_Hand',0) if 'B_R_Hand' in f.s.B else np.array([-.3,-.1,.6]); H=max(v[:,2].max() for v,*_ in f.rows(0,1)[:2])
    for n,a,e,at in (('face',-20,0,(0,-.1,H-.2)),('chest',-15,5,(0,-.15,H*.58)),('hand',-60,5,tuple(t)),('legs',-10,0,(-.1,-.1,H*.22))): I.append(f.render(0,a,e,at,.30,560,1,2,1.,1)); L.append('accepted mm6_dwa1: '+n+', 1 m')
    board(I,4,'05_materials_1m_beside_mm6_dwa1.png',L)
if do('06'):
    I=[]; L=[]; res=1000; W=560; size=2.0
    for k,p_ in ((0,795),(1,796),(2,797)):
        for v,a in ((0,0),(2,-90)): I.append(sprite(f'sta{v}',p_,top*res/size,W,res,res/2-(top-.9)*res/size)); L.append(f'original {604+k}, palette {p_}'); I.append(m.render(0,a,0,(0,0,.9),size,res,W/res,2,0,k)); L.append(f'model {604+k}')
    board(I,6,'06_three_looks_beside_originals.png',L[:]) if False else board([I[k] for k in (0,1,4,5,8,9,2,3,6,7,10,11)],6,'06_three_looks_beside_originals.png',[L[k] for k in (0,1,4,5,8,9,2,3,6,7,10,11)])
if do('07'):
    prop=lambda k:(lambda g,t:np.vstack([g.acc(p['attributes']['POSITION']).astype(float)@t[:3,:3].T+t[:3,3] for p in g.d['meshes'][0]['primitives']])@C.T)(m.props[k],m.s.B[k][0]); q=prop('LeafShield'); c=(q.max(0)+q.min(0))/2; n=m.s.B['LeafShield'][0]; I=[]; L=[]
    for t,a,e,at,z in (('shield outside',90,0,tuple(c),1.75),('shield inside',-90,0,tuple(c),1.75),('shield from behind',150,0,tuple(c),1.75),('blade',-90,0,tuple(prop('ForearmBlade').mean(0)),.95),('blade front',0,0,tuple(prop('ForearmBlade').mean(0)),.95)): I.append(m.render(0,a,e,at,z,900,.8,2,0,1)); L.append(t)
    board(I,5,'07_shield_and_blade.png',L)
if do('08'):
    I=[]; L=[]
    for k in 'RL':
        for a in (0,-60,-120,180,120,60): I.append(m.render(0,a,8,tuple(m.s.point(f'B_{k}_Hand',0)+[0,-.02,-.05 if k=='R' else 0]),.26,480,1,2,1.,1)); L.append(f'hand {k} {a}, 1 m')
    board(I,6,'08_hands_1m.png',L)
def film(f,clip,az,el,at,size,persp,cols=8,step=1,res=360):
    q=natf(W_).load(clip); n=len(q.s.t); ids=range(0,n,step); board([q.render(i,az,el,at,size,res,.95,1,persp,1) for i in ids],cols,f,[f'{i}  {q.s.t[i]:.3f} s' for i in ids])
if do('09'): film('09_film_attack_eye.png','Attack',0,0,(0,-.25,1.25),2.0,1.75)
if do('10'): film('10_film_attack_left.png','Attack',90,0,(0,-.35,1.0),2.5,0)
if do('11'):
    q=natf(W_).load('Dead'); c=(0,.25,.15); hp=q.s.point('B_Pelvis',3); c=(hp[0],hp[1],.2); board([q.render(3,a,e,c,s,620,1.2,2,0,1) for a,e,s in ((0,12,2.1),(90,12,2.1),(180,12,2.1),(-90,12,2.1),(0,88,2.1),(0,12,.9),(180,12,.9),(120,40,.9))],4,'11_corpse.png',['front','left','back','right','above','hip, front','hip, back','hip, from above'])
if do('12'):
    I=[]; L=[]
    for clip,ids in (('Walk2',(0,6,12,18)),('Sprint',(0,4,8,12)),('Hit',(3,7,11,15)),('Cast',(6,13,20,30)),('Death',(5,10,16,24))):
        q=natf(W_).load(clip)
        for i in ids: I.append(q.render(i,-30,6,(0,0 if clip!='Death' else .2,.9),2.4,420,.95,1,0,1)); L.append(f'{clip} {i}')
    board(I,10,'12_other_clips.png',L)
