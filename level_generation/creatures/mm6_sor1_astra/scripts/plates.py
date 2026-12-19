"""LOD0 and source comparison sheets. Party eye 1.50 m."""
from motion import *
from sheets import font,Image,ImageOps,ImageDraw
import ctypes as ct
draw=ct.CDLL(str(work/'clay.so')).drawClay
draw.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
draw.restype=None
light={'Hair':.54,'Beard':.48,'Brow':.3,'Lip':.68,'Pupil':.1,'Iris':.36,'Limbus':.26,'Lash':.42,
       'Robe':.76,'Wing':.66,'Belt':.39,'Sleeve':.77,'Trousers':.46,'Lining':.4,'Shoe':.51,
       'Sole':.28,'Gold':1.17,'Cuff':1.02,'Brocade':.54,'Collar':.68,'Gem':.4}
color=np.array([light.get(t,.96) for t in tags]+[.83]*len(pfaces))
allfaces=np.r_[tri,pfaces+len(V)]
def posed(g):
    return np.vstack([skinning(g),apply(g[index['B_Staff']]@bind[index['B_Staff']],wood)]),allfaces,color
def source(role,k):
    clip=clips[role][0]
    t=times(role,2)[int(k*2)]
    file=W/f'{clip}_{t:.6f}.npz'
    if file.exists():
        a=np.load(file)
        return a['v'],a['f'],1.
    v,f=[],[]
    for x,y in king.skinned_positions(king.world(king.sample(clip,t))):
        f.extend(y+len(v))
        v.extend(1000*x@C.T)
    v,f=np.array(v),np.array(f)
    np.savez(file,v=v,f=f)
    return v,f,1.
def render(data,angle=0,size=310,span=2320,center=(0,-85,875),distance=4650,res=2,eye=1500):
    v,faces,tone=data
    d=turn(Z,angle)@(-Y)
    a=turn(Z,angle)@X
    z=eye-center[2]
    d=unit(distance*d+z*Z)
    R=np.array([a,np.cross(d,a),d]).T
    q=(v-center)@R
    n=size*res
    q[:,:2]=n/2+q[:,:2]*[1,-1]*(n/span)/(1-q[:,2:]/distance)
    q[:,2]=5-q[:,2]*.001
    u,vv,w=v[faces].transpose(1,0,2)
    raw=np.cross(vv-u,w-u)
    raw/=np.maximum(1e-8,np.linalg.norm(raw,axis=1)[:,None])
    nn=np.array([np.bincount(faces.ravel(),np.repeat(r,3),minlength=len(v)) for r in raw.T]).T
    nn/=np.maximum(1e-8,np.linalg.norm(nn,axis=1)[:,None])
    nn=nn@R
    sh=52+131*np.maximum(0,nn@[-.51,.49,.705])+48*np.maximum(0,nn[:,2])+66*np.maximum(0,nn@[.83,.43,-.35])**2
    p=np.ascontiguousarray(np.dstack((q[faces],sh[faces]*np.asarray(tone).reshape(-1,1))),np.float32)
    img=np.full((n,n),118,np.float32)
    depth=np.full((n,n),20,np.float32)
    draw(n,n,img.ctypes.data,depth.ctypes.data,len(p),p.ctypes.data)
    for j in (3,12):
        for axis in (0,1):
            gap=depth-np.roll(depth,j,axis)
            img-=np.clip(gap*300,0,7)*(gap<2)
    return Image.fromarray(img.clip(0,255).astype('uint8')).resize((size,size),Image.Resampling.LANCZOS)
def compare():
    n=304
    sheet=Image.new('L',(16*n+16,10*(n+40)),30)
    pen=ImageDraw.Draw(sheet)
    for j,(role,(src,m)) in enumerate(clips.items()):
        g=np.load(W/(role+'_bake.npy'))[::2]
        row=j*(n+40)
        pen.text((9,row+3),f'{src}     /     {role}    {m/30:.2f} s',fill=222,font=font(23,True))
        pen.text((8*n+25,row+3),role,fill=248,font=font(23,True))
        for b,k in enumerate(np.linspace(0,m,8).round().astype(int)):
            for i,data in enumerate([source(role,k),posed(g[k])]):
                tile=render(data,size=n,**lens(role))
                sheet.paste(tile,((b+8*i)*n+i*16,row+33))
    sheet.save(out/'donors.png')
def lens(role):
    if role in ('Death','Dead'):return dict(center=(-102,-620,730),span=3040,distance=5000)
    if role=='Hit':return dict(center=(-157,-100,905),span=3150)
    if role in ('Cast','Strike'):return dict(center=(0,-150,1010),span=2890)
    return dict(center=(0,-120,908),span=2430)
def load_clip(role):return np.load(W/(role+'_bake.npy'))
def sheet(path,rows,n=348):
    count=max(len(row) for label,row in rows)
    pic=Image.new('L',(n*count,(n+41)*len(rows)),31)
    pen=ImageDraw.Draw(pic)
    for j,(label,row) in enumerate(rows):
        h=j*(n+41)
        pen.text((10,h+4),label,fill=235,font=font(22,True))
        for i,tile in enumerate(row):
            pic.paste(tile,(n*i,h+35))
    pic.save(out/(path+'.png'))
def strip(role):
    n=344
    G=load_clip(role)
    k=np.linspace(0,len(G)-1,12).round().astype(int)
    if role=='Strike':k=np.array([0,5,10,15,20,25,29,31,36,43,54,68])
    if role=='Death':k=np.array([0,7,18,29,36,43,51,59,68,76,85,96])
    if role in ['Attack','Cast','Strike']:
        t={'Attack':45,'Cast':51,'Strike':36}[role]
        k[np.abs(k-t).argmin()]=t
    def donor(i):return source(role,i/2)
    def actor(i):return posed(G[i])
    rows=[]
    for angle,label in [(0,'Front'),(90,'Left'),(180,'Back')]:
        for f,name in [(donor,'King   /   '+clips[role][0]),(actor,'Astra   /   '+role)]:
            row=[render(f(i),angle,n,**lens(role)) for i in k]
            rows.append((f'{name}     ·     {label}     ·     '+ '     '.join(f'{i/60:.3f}' for i in k)+' s',row))
    which=dict(Standing='st',Walking='wk',Jog='wk',Fidget='fi',Death='dy',Dead='dy',Hit='wi').get(role,'at')
    sprites=sorted((P.parent/'mm6_sor1/native').glob(f'sor1{which}*.png'))
    if which!='st':sprites=[p for p in sprites if p.stem.endswith('0')]
    row=[]
    for file in sprites:
        im=Image.open(file).convert('RGBA')
        tile=Image.new('L',(n,n),118)
        scale=min((n-20)/max(im.size),2.8)
        im=im.resize(tuple(int(a*scale) for a in im.size),Image.Resampling.NEAREST)
        tile.paste(im.convert('L'),((n-im.width)//2,n-10-im.height),im)
        row.append(tile)
    rows.append(('MM6    /    '+', '.join(p.stem for p in sprites),row))
    sheet(role,rows,n)
    print(role,flush=True)
def details():
    g=load_clip('Standing')[0]
    sheet('turntable',[('Standing     ·     '+str(q)+'° onwards',[render(posed(g),a,456,2110) for a in range(q,q+120,30)]) for q in (0,120,240)],456)
    hands=[]
    for role,k,sock in [('Standing',0,'Left'),('Standing',0,'Right'),('Strike',27,'Left'),('Attack',45,'Left'),('Fidget',86,'Left')]:
        f=load_clip(role)[k]
        center=anchor(f,'Socket_Palm_'+sock)
        start=40 if sock=='Left' else -160
        v,faces,tone=posed(f)
        visible=(np.isin(tags,['Hand','Nail','Wrist','Cuff','Gather'])&
                 ((V[tri[:,1],0]>0)==(sock=='Left')))
        shaft=(wood[pfaces,2].min(1)<495)&(wood[pfaces,2].max(1)>-310)
        mask=np.r_[visible,shaft & (sock=='Right' or role=='Strike')]
        close=(v,faces[mask],tone[mask])
        if role=='Strike':start=12
        hands.append((f'{role}     ·     {sock}    /    {k/60:.3f} s',
            [render(close,a,446,258,center,1130,eye=center[2]+68) for a in range(start,start+360,90)]))
    sheet('hands',hands,446)
    for role in ['Strike','Attack']:
        rows=[]
        G=load_clip(role)
        for block in np.array_split(np.linspace(0,len(G)-1,12).round().astype(int),4):
            row=[]
            for k in block:
                f=G[k]
                row.append(render(posed(f),0,784,1060,anchor(f,'Spine3'),3900))
            rows.append((role+'     ·     '+'     /     '.join(f'{k/60:.3f} s' for k in block),row))
        sheet('wings_'+role,rows,784)
    for role,k in [('Death',len(load_clip('Death'))-5),('Dead',0)]:
        f=load_clip(role)[k]
        rows=[]
        for d in [3000,4000,5000]:
            row=[render(posed(f),a,510,3150,(-110,-660,180),d) for a in range(0,360,40)]
            rows.append((f'{role}     ·     {k/60:.3f} s     ·     eye 1.50 m    /    {d/1000:g} m     ·     40° increments',row))
        sheet('floor_'+role,rows,510)
    rows=[]
    for dist in [1300,3000,5000]:
        row=[]
        for role,k in [('Standing',0),('Fidget',78),('Attack',45),('Cast',51)]:
            f=load_clip(role)[k]
            row.append(render(posed(f),0,520,dist*.32,anchor(f,'Head'),dist))
        rows.append((f'Eye 1.50 m    /    {dist/1000:g} m     ·     Standing     /     Fidget     /     Attack     /     Cast',row))
    sheet('../head_game',rows,520)
if __name__=='__main__':
    if 'details' not in sys.argv:
        compare()
        for role in sys.argv[1:] or clips:strip(role)
    details()
