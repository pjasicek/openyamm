"""STOP A contact sheets rendered from exported triangles. No UVs or textures."""
from stage import *
import sys
s=Stage().load('Standing')
bg=(49,53,60)
def fill(pic,h,w):
    im=Image.new('RGB',(w,h),bg)
    im.paste(pic,((w-pic.width)//2,(h-pic.height)//2),pic if pic.mode=='RGBA' else None)
    return im
def native(i):
    im=Image.open(P.parent/f'mm6_natf/native_variants/natfsta{i}_796.png').convert('RGBA')
    return im.crop(im.getbbox())
def pair(l,r):
    a=Image.new('RGB',(l.width+r.width,l.height),bg)
    a.paste(l);a.paste(r,(l.width,0))
    return a
def hand_detail(hand,i,a,at,size,res,bind=False,ss=1,elevation=0):
    # Cut away the rest of the figure and the leaf so it cannot hide the grip.
    which='LeafShield' if hand=='L' else 'ForearmBlade'
    arm=np.char.startswith(s.own,'B_'+hand+'_Forearm') | (s.own=='B_'+hand+'_Hand')
    arm|=np.char.startswith(s.own,'B_'+hand+'_Finger')
    face=arm[s.f].all(1)&np.isin(s.labels[s.f[:,0]],['Skin','Cuff.R','Strap.L','Strap.R'])
    v=s.v[:,:3]@C.T if bind else s.pose(i)
    f=s.f[face];colour=s.c[face]
    if not bind:
        _,pf,pc,names=s.props[which]
        active=~np.isin(names[pf[:,0]],['Green','Rib','Tan','Hide'])
        f=np.vstack([f,len(v)+pf[active]])
        colour=np.vstack([colour,pc[active]])
        v=np.vstack([v,s.prop(which,i)])
    return view(v,f,colour,az=a,el=elevation,at=at,res=res,wh=1,size=size,ss=ss)
def character(crop=None):
    s.load('Standing')
    poses=[]
    for i,angle in enumerate([0,-45,-90,-135,180]):
        im=native(i)
        h=506
        im=im.resize((round(im.width*h/im.height),h),Image.Resampling.NEAREST)
        poses.append(pair(fill(im,h+30,322),photo(s.pic(12,angle,res=536,wh=.825,ss=2,size=1.642*536/506,at=(0,-.045,.821)))))
    if crop is not None: poses.append(crop)
    board(poses,2,A/'01_sprite.png',['Front','Blade quarter','Profile','Back quarter','Back','Standing detail     /     GLB                                              /     Bake source'])
    v=s.pose(0)
    with (A/'parts.txt').open('w') as f:
        for k,(_,ff,cc,ll) in {'body':(v,s.f,s.c,s.labels),**s.props}.items():
            print(k,len(ff),file=f)
            for n in np.unique(ll):print(n,(ll[ff[:,0]]==n).sum(),file=f)
        print('joints',len(s.names),'influences',int(np.count_nonzero(s.w,axis=1).max()),file=f)
        print('standing',v[:,2].min(),v[:,2].max(),'world height',v[:,2].max()*107.88625268173915,file=f)
        w=s.prop('LeafShield',0)
        from scipy.spatial.distance import pdist
        print('shield span',pdist(np.unique(w,axis=0)).max(),file=f)
        for k in ('Hair','Band','Waist','Loin','Panel.L'):
            x=v[s.labels==k]
            print(k,'width,depth,base,top',np.round([*np.ptp(x,axis=0)[:2],x[:,2].min(),x[:,2].max()],5),file=f)
        for k in ('B_R_Calf','B_L_Calf','B_L_UpperArm','B_R_UpperArm','B_Head'):
            print(k,s.point(k,0),file=f)
        a=v[(s.labels=='Skin') & (v[:,2]>1.229)&(v[:,2]<1.275)]
        print('shoulder envelope',np.ptp(a,axis=0),file=f)
def sprite_head(i,height=566,shoulders=False):
    # The enlarged lead sheet uses 10x nearest pixels and a 6 px gutter.
    x,y=[(715,20),(2001,20),(3486,20),(2211,776)][i]
    w,h=(1140,730) if shoulders else (472,464)
    source=Image.open(P/'review/lead_native/head.png').convert('RGB')
    if shoulders and i==1: x+=130
    src=source.crop((x-w//2,y,x+w//2,y+h))
    src=src.resize((round(w*height/400),round(h*height/400)),Image.Resampling.NEAREST)
    result=Image.new('RGB',(src.width,src.height+22),(105,105,105))
    result.paste(src,(0,22))
    return result
def head_sheet(cells,file):
    board([pair(fill(sprite_head(i),700,700),photo(pic)) for i,pic in enumerate(cells)],2,A/file)
def head():
    s.load('Standing')
    head_sheet([s.pic(12,a,at=(0,-.025 if a==-90 else -.045,1.496),size=.31,wh=1,res=700,ss=2,keep=[]) for a in [0,-43,-90,180]],'20_head.png')
def revision():
    feathers()
    blade()
    cloth()
    head()
def blade():
    s.load('Standing')
    p=s.point('B_R_Hand',12)
    cells=[s.pic(12,a,at=p+[0,-.04,.025],size=1.12,res=760,wh=.61,ss=2,keep=['ForearmBlade']) for a in [0,-65,-105,180]]
    anchor=s.point('ForearmBlade',12)
    cells.extend(s.pic(12,a,e,at=anchor,size=.24,res=760,wh=.61,ss=2,keep=['ForearmBlade']) for a,e in [(0,0),(-65,-28),(-105,-4),(180,0)])
    board(cells,4,A/'09_blade.png')
def feathers():
    s.load('Standing')
    arm=np.array([n.startswith(('B_L_UpperArm','B_L_Forearm','B_L_Finger','B_L_Hand')) for n in s.own])
    cells=[]
    for n,size in [('Cap',.36),('Cuff.R',.34),('HipFur',.468)]:
        v=s.pose(12)
        part=v[s.labels==n]
        at=(part.min(0)+part.max(0))/2
        for a in [0,-90,180]:
            right=np.array([k.startswith(('B_R_UpperArm','B_R_Forearm','B_R_Finger','B_R_Hand')) for k in s.own])
            if n=='HipFur': mask=~right & ~arm
            elif n=='Cuff.R': mask=right & ~np.char.startswith(s.labels,'Cap')
            else: mask=(s.labels!='Hair') & ~np.char.startswith(s.labels,'Cuff')
            face=mask[s.f].all(1)
            cells.append(view(v,s.f[face],s.c[face],a,3,at=at,size=size,res=512,wh=1,ss=2))
    board(cells,3,A/'05_feathers.png')
def cloth():
    cells=[];labels=[]
    for k,j in [('Attack',14),('Attack',16),('Attack',19),('Attack',23),('Walk2',7),('Jog',10),('Sprint',13)]:
        s.load(k)
        p=s.point('B_Pelvis',j)+[0,-.1,-.16]
        for a,e in [(0,-16),(-110,5),(100,7),(180,0),(-32,49)]:
            cells.append(s.pic(j,a,e,at=p,res=336,size=.88,wh=1.12,ss=2,keep=[]))
            labels.append(f'{k}  {j}     {a:+d}/{e:+d}')
    board(cells,5,A/'16_cloth.png',labels)
def side():
    s.load('Attack')
    board([s.pic(i,-90,at=(0,-.24,1.055),res=344,wh=1.03,size=2.31,ss=2)
           for i in range(len(s.t))],8,A/'Attack_-90.png',[f'Attack    {j}     {t:.3f} s' for j,t in enumerate(s.t)])
def grips(clips=None):
    for k in clips or s.clips:
        s.load(k)
        attack=k=='Attack'
        ids=pick(s,10) if not attack else [0,3,6,9,11,13,14,15,16,17,18,19,20,22,25,28]
        cells=[];labels=[]
        # Avoid looking up the forearm cut plane as the shield lands.
        left=110 if k in ('Death','Dead') else -104
        for hand,angles_ in [('R',(0,-83)),('L',(0,left))]:
            for a in angles_:
                for i in ids:
                    bone='B_'+hand+'_Hand'
                    p=s.point(bone,i)-.064*C@s.B[bone][i,:3,0]
                    ids_hand=np.char.startswith(s.own,'B_'+hand+'_Finger')
                    assert abs(s.pose(i)[ids_hand]-p).max()<.126
                    cells.append(hand_detail(hand,i,a,p,.394,320)[:,48:272])
                    labels.append(f'{hand}  {a:+d}  {s.t[i]:.3f}')
        board(cells,8 if attack else 5,A/f'{k}_grip.png',labels)
def realtime():
    s.load('Attack')
    # Third zero-based sprite frame, three 2-unit holds, each unit 8 ticks at 128 Hz.
    contact=3*2*8/128
    times=np.arange(20)/24
    keys=[sample(s,t*.543/contact if t<=contact else .543+t-contact) for t in times]
    s.B={n:np.stack([f(n) for f in keys]) for n in s.B}
    s.M=np.stack([s.B[n] for n in s.names],1)@s.ib[None]
    cells=[];labels=[]
    for i,t in enumerate(times):
        cell=s.pic(i,0,at=(0,0,1.50),size=4.54,res=540,wh=1,persp=3.1,ss=2)
        cells.append(cell[183:523,92:448])
        labels.append(f'{t:.3f} s'+('  impact' if i==9 else ''))
    board(cells,5,A/'14_realtime.png',labels)
def attack():
    s.load('Attack')
    prior=Stage(Live/'mm6_natf.glb',{k:Live/f'mm6_natf_{n}.glb' for k,n in [('ForearmBlade','blade'),('LeafShield','shield')]}).load('Attack')
    cells=[];labels=[]
    for a in (0,-80):
        for g,name in ((prior,'Previous'),(s,'New')):
            for t in (0,.167,.30,.40,.50,.533,.633,.80):
                i=int(abs(g.t-t).argmin())
                cells.append(g.pic(i,a,at=(0,-.23,1.04),size=2.34,res=320,wh=1,mono=True))
                labels.append(f'{name}    {g.t[i]:.3f}')
    board(cells,8,A/'10_old_new.png',labels)
    ids=[0,5,9,11,12,13,14,15,16,17,18,19,20,23,28]
    # Off-axis crop from an upright eye at 1.50 m on the line of attack.
    cells=[]
    for i in ids:
        c=s.pic(i,0,at=(0,0,1.50),size=4.48,res=514,wh=1,persp=3.1,ss=2)
        cells.append(c[161:501,87:427])
    board(cells,5,A/'11_victim.png',[f'{s.t[i]:.3f} s' for i in ids])
    cells=[]
    for a in (0,-90):
        im=photo(s.pic(16,a,at=(0,-.38,1.),size=2.64,res=820,wh=1,ss=2))
        draw=ImageDraw.Draw(im)
        for k,color in [('B_R_Hand','#94e3ef'),('B_L_Hand','#96db87'),('BladeTip','#fcbc56')]:
            pts=[]
            for i in range(len(s.t)):
                x,y,z=s.point(k,i)
                pts.append((410+(x if a==0 else -y-.38)*820/2.64,410-(z-1)*820/2.64))
            draw.line(pts,fill=color,width=2)
            for i,(x,y) in enumerate(pts):
                r=6 if i==16 else 3
                draw.ellipse((x-r,y-r,x+r,y+r),fill='white' if i==16 else color)
                if i in (0,5,9,12,14,15,16,17,19,22,26) and k=='BladeTip':draw.text((x+4,y-15),str(i),fill='white')
        for j,(k,color) in enumerate([('Right hand','#94e3ef'),('Left hand','#96db87'),('Blade tip at 30 Hz','#fcbc56'),('Frame 16','#fff')]):draw.text((14,16+j*18),k,fill=color)
        cells.append(im)
    board(cells,2,A/'12_path.png')
    realtime()
    for k in ['Attack','Cast']:
        s.load(k)
        ids=[4,8,10,12,14,16,18,20] if k=='Attack' else [3,6,9,11,13,15,19,26]
        board([s.pic(i,a,at=s.point('B_R_UpperArm',i),size=.58,res=320,wh=1,ss=1) for a in [0,-45,-90,45,90] for i in ids],len(ids),A/(k+'_shoulders.png'))
if __name__=='__main__':
    for action in sys.argv[1:] or ['character','revision']:
        globals()[action]()
