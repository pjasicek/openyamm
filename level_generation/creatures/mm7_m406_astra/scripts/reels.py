"""Review the actual Blender deformation, the local unmodified sword and the source actors."""
from study import *
from boards import neighbor
from PIL import Image,ImageDraw,ImageFont
import json
from pathlib import Path
from photos import sheet
native=P.parent/'mm7_m406/native'
film=W/'film'
film.mkdir(exist_ok=True)
strips=out/'strips'
strips.mkdir(exist_ok=True)
clipsdir=out/'clips'
clipsdir.mkdir(exist_ok=True)
fg=(238,234,222)
bg=(36,41,50)
def label(im,txt,x=12,y=7,size=14,color=fg):
    ImageDraw.Draw(im).text((x,y),txt,fill=color,font=ImageFont.truetype('DejaVuSans.ttf',size))
def actual(role):
    return np.concatenate([np.load(W/f'{role}_{part}.npy') for part in ('actual','prop')],axis=1)
def view(v,t,angle=0,w=440,h=560,center=(0,0,925),span=2000,dist=0,elev=0,tint=False,aa=1):
    a,e=np.radians([angle,elev])
    z=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    x=np.array([np.cos(a),np.sin(a),0])
    y=np.cross(z,x)
    Wd,Ht=w*aa,h*aa
    Xp,Yp,d=((v-center)@np.array([x,-y,-z]).T).T
    scale=Ht/span
    if dist:
        assert (dist+d).min()>1
        scale=scale*dist/(dist+d)
    proj=np.stack((Xp*scale+Wd/2,Yp*scale+Ht/2,3000+d),axis=-1)
    A,B,C=v[t].transpose(1,0,2)
    nn=normal(np.cross(B-A,C-A))
    n=normal(np.stack([np.bincount(t.ravel(),weights=np.repeat(i,3),minlength=len(v)) for i in nn.T],axis=-1))
    nn=normal(n[t]+.21*nn[:,None])
    l=np.maximum(0,nn@unit(.8*z-.53*x+.83*y))
    rim=np.maximum(0,nn@unit(-.4*z+.78*x+.47*y))
    val=(.34+.75*l+.46*rim**3+.2*np.maximum(0,nn@unit(z+.5*x)))
    if tint:
        rgb=colors[:,None]*val[:,:,None]
        gloss=.69*np.maximum(0,nn@unit(.87*z-.35*x+.5*y))**26
        rgb+=steel[:,None,None]*gloss[:,:,None]*118
        lanes=raw[T[dye],2]+.57*raw[T[dye],0]
        field=np.zeros((len(t),3),'f')
        field[dye]=lanes
    else:rgb=(170*val)[:,:,None]
    p=np.empty((len(t),3,4),'f')
    p[:,:,:3]=proj[t]
    def paint(c):
        im=np.zeros((Ht,Wd),'f')
        dep=np.full_like(im,1e5)
        p[:,:,3]=c
        photos.draw(Wd,Ht,im.ctypes.data,dep.ctypes.data,len(t),p.ctypes.data)
        return im,dep
    if tint:
        col=np.stack([paint(k)[0] for k in rgb.transpose(2,0,1)],axis=-1)
        f,dep=paint(field)
        sel=(f>1054)&(f<1190)&((f-1054)%48<32)
        col[sel]=col[sel,2,None]*np.array([1.37,1.35,1.31])
    else:
        g,dep=paint(rgb[:,:,0])
        col=g[:,:,None]*[1,.997,.96]
    mask=dep<1e5
    grad=np.linspace((60,70,83),(87,94,104),Ht,dtype=np.float32)
    result=np.broadcast_to(grad[:,None,:],(Ht,Wd,3)).copy()
    result[mask]=col[mask]
    im=Image.fromarray(np.uint8(np.clip(result,0,255)))
    return im.resize((w,h),Image.Resampling.LANCZOS) if aa>1 else im
colors=np.vstack((mesh['color'],np.tile([181,190,196],(len(F),1))))
steel=np.r_[mesh['steel'],np.ones(len(F),bool)]
dye=np.flatnonzero(tags=='Dye')
def placed(v,t,a,w,h,body,span,ctr,aa=1,elev=0):
    # Fit the whole sequence with one lens and one floor per row.
    return view(v,t,a,w,h,ctr,span,elev=elev,tint=body,aa=aa)
def framebox(seq,a,w,h,base):
    angle=np.radians(a)
    u=np.array([np.cos(angle),np.sin(angle),0])
    v=np.concatenate([q for q,t in seq])
    x=v@u
    lo,hi=x.min(),x.max()
    bottom=min(0,v[:,2].min())
    top=max(v[:,2].max(),base)
    span=max((hi-lo)*h/w,top-bottom)*1.06
    return span,(lo+hi)*.5*u+Z*(top+bottom)*.5
def video(role):
    v=actual('Standing' if role=='Turntable' else role)
    path=film/role
    path.mkdir(exist_ok=True)
    turn=role=='Turntable'
    angles=[0,90] if not turn else [0]
    w,h=(520,576) if not turn else (720,720)
    seq=[(k,tri) for k in v]
    box=[framebox(seq,a,w,h,0) for a in angles]
    count=120 if turn else (len(v)-1 if role in stride or role=='Standing' else len(v))
    for j in range(count):
        frame=Image.new('RGB',(len(angles)*w,h+46),bg)
        for i,a in enumerate(angles):
            span,center=box[i]
            if turn:
                a=j*3
                span,center=2070,(0,0,875)
            pic=placed(v[0 if turn else j],tri,a,w,h,True,span,center,elev=7 if turn else 0)
            frame.paste(pic,(w*i,46))
        label(frame,'M406   /   '+role,17,10,19)
        label(frame,f'{3*j:03}°' if turn else f'FRONT      +      LEFT            {j/60:.3f} s',frame.width-(80 if turn else 275),13)
        frame.save(path/f'{j:03}.jpg',quality=95,subsampling=0)
    return count
def model_pose(model,clip,t,installed):
    w=model.world(model.sample(clip,t))
    vert=[]
    tris=[]
    offset=0
    for v,f in model.skinned_positions(w):
        vert.append(1000*v@C.T)
        tris.append(f+offset)
        offset+=len(v)
    if installed:
        blade=w[labels_for(model).index('Sword')]
        vert.append((weapon['v']@blade[:3,:3].T+blade[:3,3]*1000)@C.T)
        tris.append(F+offset)
    return np.vstack(vert),np.vstack(tris)
def labels_for(model):return [n.get('name') for n in model.glb.json['nodes']]
def sprite(role,p,a,w,h):
    letter,frames={'Attack':('a',6),'Standing':('s',1),'Death':('d',4),'Dead':('x',1),
                   'Fidget':('f',6),'Hit':('n',6)}.get(role,('w',8))
    f=min(frames-1,int(p*frames))
    number=0 if letter in 'dfx' else a//45
    im=Image.open(native/f'm406{letter}{chr(97+f)}{number}.png').convert('RGBA')
    im=im.crop(im.getbbox())
    k=min((w-4)/im.width,(h-5)/im.height)
    im=im.resize((int(k*im.width),int(k*im.height)),Image.Resampling.NEAREST)
    result=Image.new('RGB',(w,h),(64,74,86))
    result.paste(im,((w-im.width)//2,h-im.height-3),im)
    return result
def strip(role,old):
    v=actual(role)
    loop=role in stride or role=='Standing'
    frames=np.rint(np.linspace(0,len(v)-1,12,endpoint=not loop)).astype(int)
    if role=='Attack':frames=[0,15,24,30,36,41,43,45,48,52,65,88]
    times=np.array(frames)/60
    phase=times/(roles[role]/30)
    donor=clips[role]
    dt=timing(role,times,max(m.clip_times(donor))) if role!='Dead' else np.full(12,max(m.clip_times(donor)))
    if role=='Attack':
        actor=source('clansoldier')
        dt=chop_clock(times)
    else: actor=m
    row1=[model_pose(actor,donor,t,False) for t in dt]
    row2=[model_pose(old,role,t,True) for t in phase*max(old.clip_times(role))]
    row3=[(v[f],tri) for f in frames]
    for angle in ([0,90,180] if loop else [0,90]):
        w,h=132,166
        name={0:'front',90:'left',180:'back'}[angle]
        page=Image.new('RGB',(98+12*(w+1),52+4*(h+2)),bg)
        label(page,'M406     /     '+role+'     /     '+name.upper(),12,6,16)
        label(page,('Clan    ' if role=='Attack' else 'MM9    ')+donor+'      •      aligned by action phase     /     time on the new clip',535,8,13)
        for j,t in enumerate(times):label(page,f'{t:.3f}',141+j*(w+1),31,13)
        for i,seq in enumerate([None,row1,row2,row3]):
            y=52+i*(h+2)
            label(page,['Sprite','MM9','Installed','Astra'][i],9,y+h//2-10,15)
            if seq:span,center=framebox(seq,angle,w,h,0)
            for j in range(12):
                if not seq:im=sprite(role,phase[j],angle,w,h)
                else:im=placed(*seq[j],angle,w,h,i==3,span,center,aa=2)
                page.paste(im,(98+j*(w+1),y))
        page.save(strips/f'{role}_{name}.png')
def stills():
    v=actual('Standing')[0]
    def tile(txt,*args,**kw):
        return caption(view(*args,**kw,aa=2),txt)
    sheet([tile(t,v,tri,a,423,584,(0,0,947),2060,4000,7.8,True) for a,t in
           [(0,'Standing    /    4 m'),(-37,'Three-quarter'),(90,'Left')]],3).save(out/'standing.png')
    vs=actual('Attack')
    sheet([tile(f'{i/60:.3f} s',vs[i],tri,0,440,355,(0,0,1500),3690,3060,0,True) for i in
           [25,36,42,44,45,48]],3).save(out/'eye.png')
    tile('Attack    /    0.750 s    /    4 m',vs[45],tri,0,660,780,(0,0,862),2280,4000,9.0,True).save(out/'impact.png')
    for role in ['Death','Dead']:
        v=actual(role)[-1 if role=='Death' else 0]
        pics=[]
        for d in [3000,4000,5000]:
            for angle in range(0,360,40):
                elev=np.degrees(np.arctan2(1330,d))
                dist=np.hypot(1330,d)
                pics.append(tile(f'{angle}°    /    {d//1000} m',v,tri,angle,380,272,(0,120,170),1850,dist,elev,True))
            sheet(pics,3).save(out/f'{role}_{d//1000}m.png')
            pics=[]
    v=actual('Standing')[0]
    squad=[]
    for name,k,scale in [('MM6 guard','mm6_gua',107.27),('MM7 peasant','mm7_m352',105.74),('Installed guard','mm7_m406',119),('Astra','',119)]:
        d=neighbor(k) if k else dict(v=v,tri=tri)
        squad.append(tile(name,d['v'],d['tri'],0,350,525,(0,0,110000/scale),235000/scale,tint=not k))
    sheet(squad,4).save(out/'lineup.png')
if __name__=='__main__':
    if 'stills' in sys.argv:stills()
    if 'strips' in sys.argv:
        old=Model(Glb(W/'before_install/mm7_m406.glb'))
        for role in roles:
            strip(role,old)
            print(role,flush=True)
    if 'video' in sys.argv:
        with (film/'counts.txt').open('w') as result:
            for role in [*roles,'Turntable']:
                count=video(role)
                print(role,count,flush=True)
                print(role,count,file=result,flush=True)
