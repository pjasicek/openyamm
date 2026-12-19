"""Matched lighting for the v4, S5 and New Sorpigal review renders."""
from pixels4c import *
from studio import buffer
from scipy.ndimage import map_coordinates
from functools import lru_cache

cache=w/'s5a'
folder=out/'s5a'
v4=target.with_name(P.name+'_v4.glb')
new=cache/'candidate.glb'
pfem=P.parents[2]/'assets_source/worlds/mm6/models/mm6_pfem.glb'
background=(42,48,54)

@lru_cache(maxsize=6)
def load(path,level):
    g=Glb(path)
    model=Model(g)
    parts=[]
    for pr in g.json['meshes'][level]['primitives']:
        a={k:g.accessor(x) for k,x in pr['attributes'].items()}
        t=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        mat=g.json['materials'][pr['material']]
        ext=mat.get('extras',{})
        def rgb(slot):
            return np.asarray(img(g,slot['index']))[:,:,:3]
        tex=rgb(mat['pbrMetallicRoughness']['baseColorTexture'])
        mask=rgb(ext['openyamm_region_mask']) if 'openyamm_region_mask' in ext else None
        parts.append((a,t,tex,mask,ext))
    return model,parts

def pose(path,level=0,key='Standing',frame=0):
    model,parts=load(path,level)
    world=model.world(model.sample(key,frame/60))
    skin=world[model.joints]@model.inverse_binds
    vs=[];ts=[];uv=[];ns=[]
    for a,t,*_ in parts:
        tf=np.einsum('vk,vkij->vij',a['WEIGHTS_0'],skin[a['JOINTS_0'].astype(int)])[:,:3]
        ts.append(t+sum(map(len,vs)))
        vs.append(blender(np.einsum('vij,vj->vi',tf,np.c_[a['POSITION'],np.ones(len(tf))])))
        ns.append(unit(blender(np.einsum('vij,vj->vi',tf[:,:,:3],a['NORMAL']))))
        uv.append(a['TEXCOORD_0'])
    return np.vstack(vs),np.vstack(ts),np.vstack(ns),np.vstack(uv),parts

def render(path,angle,center,span,size,level=0,key='Standing',frame=0,user=False,aa=2,debug=False,game=False):
    v,t,n,uv,parts=pose(path,level,key,frame)
    if user:
        center=np.array(center)
        eye=np.array([0,-2,1.7])
        q,b=camera(v,eye-center,center,dist=norm(eye-center))
    else:q,b=camera(v,angle,center)
    width,height=np.array(size)*aa
    p=q[t]*[height/span,-height/span,-1]+[width/2,height/2,6]
    ids=np.rint(buffer(p,np.repeat(np.arange(1,len(t)+1)[:,None],3,1),width,height)).astype(int)-1
    y,x=np.nonzero(ids>=0)
    f=ids[y,x]
    a=p[f,:,:2]
    inv=np.linalg.inv(a[:,1:]-a[:,:1])
    c=np.einsum('ij,ijk->ik',np.c_[x,y]+.5-a[:,0],inv)
    weights=np.c_[1-c.sum(1),c]
    if user:
        weights/=((eye-v[t[f]])@b[2])
        weights/=weights.sum(1,keepdims=True)
    def interp(arr):return np.einsum('ij,ijk->ik',weights,arr[t[f]])
    coord=interp(uv)
    normal=unit(interp(n))
    colour=np.empty((len(x),3))
    start=0
    for _,tris,tex,mask,ext in parts:
        take=(f>=start)&(f<start+len(tris))
        start+=len(tris)
        if not take.any():continue
        def fetch(im):
            return sample([im],coord[take],np.zeros(take.sum()))
        dye=fetch(tex)
        if mask is not None:dye=ramp(dye[:,None],fetch(mask)[:,None],ext['openyamm_region_ramps'])[:,0]
        colour[take]=dye
    # Same soft key and fill for every subject. Shadow is derived from the actual posed triangles.
    light=unit(np.array([-.13,.68,.78] if game else [-.34,.83,.68]))@b
    lp,lb=camera(v,light,center)
    scale=1500/max(span,.36)
    pp=lp*[scale,-scale,-1]+[900,900,6]
    z=np.full((1800,1800),20.,'f')
    dst=np.zeros_like(z)
    dat=np.ascontiguousarray(np.dstack((pp[t],np.ones(t.shape))),'f')
    draw(1800,1800,dst.ctypes.data,z.ctypes.data,len(t),dat.ctypes.data)
    a=interp(pp)
    shadow=np.zeros(len(f))
    for dy,dx in [(0,0),(-3,-3),(3,3),(-3,3),(3,-3)]:
        occ=map_coordinates(z,[a[:,1]+dy-.5,a[:,0]+dx-.5],order=1,mode='constant',cval=20)
        shadow+=.2*np.clip((a[:,2]-occ-3/scale)*scale/6,0,1)
    dot=np.maximum(0,normal@light)
    rim=np.maximum(0,(normal@b.T)@unit(np.array([.88,.18,-.44])))
    factor=.41+.67*dot*(1-.55*shadow)+.17*rim**3
    if game:factor=.72+.47*dot*(1-.23*shadow)+.08*rim**3
    def compose(rgb):
        pic=np.full((height,width,3),background,'uint8')
        pic[y,x]=np.clip(rgb*factor[:,None]+.5,0,255)
        return Image.fromarray(pic).resize(size,Image.Resampling.LANCZOS)
    if debug:return ids,colour,interp(v)
    return compose(colour),compose(np.array([205.,203.,194.]))

def front(path,level=0):
    return render(path,0,(0,0,1.225),1.08,(620,990),level,user=True)[0]

def head(path,angle=0,level=0,**opts):
    return render(path,angle,(0,-.045,1.526 if path!=pfem else 1.515),.297,(450,450),level,**opts)

def torso(path,angle=0,level=0):
    return render(path,angle,(0,-.035,1.193),.622,(480,480),level)

def join(images,cols,gap=3):
    x,y=images[0].size
    pic=Image.new('RGB',((x+gap)*cols-gap,(y+gap)*((len(images)+cols-1)//cols)-gap),(24,28,33))
    for i,im in enumerate(images):pic.paste(im,((i%cols)*(x+gap),(i//cols)*(y+gap)))
    return pic


gold='#efc889'
def text(img,pos,label,size,ink):
    ImageDraw.Draw(img).text(pos,label,font=ImageFont.truetype('DejaVuSans.ttf',size),fill=ink)

def table(title,sub,rows,file,directory=folder):
    width=max(i.width for _,i in rows)
    pic=Image.new('RGB',(width+40,94+sum(43+i.height for _,i in rows)+16),(24,28,33))
    text(pic,(20,12),title,31,'#fbf8ee')
    text(pic,(20,54),sub,19,'#b1c7ce')
    y=94
    for name,i in rows:
        labels=name if isinstance(name,tuple) else (name,)
        for col,label in enumerate(labels):
            text(pic,(21+col*((i.width+3)//len(labels)),y+5),label,19,gold)
        pic.paste(i,(20,y+33))
        y+=i.height+43
    pic.save(directory/(file+'.png'))

def reference(no,size,flip=False,frame=None):
    im=Image.open(next((P/'references_hd').glob('%02d*'%no)))
    x,y,width=frame or {6:(626,509,868),7:(563,514,868),8:(497,485,868),
               1:(512,427,531),0:(512,423,531),3:(488,425,531)}[no]
    im=im.crop((x-width//2,y-width//2,x-width//2+width,y-width//2+width))
    if flip:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    crop=Image.new('RGB',im.size,background)
    crop.paste(im,mask=im.getchannel('A'))
    return crop.resize((size,size),Image.Resampling.LANCZOS)

def reviews():
    paths=[v4,new,pfem]
    table('Druidess     /     Party view','2 m distance    ·    1.70 m eye    ·    13.4° down    ·    Standing    ·    matching light',
          [(('v4','5a','New Sorpigal peasant'),
            join([front(p) for p in paths],3))],'user_view')
    if 'user' in sys.argv:return
    for fun,title,refs,width in [(head,'Jaw and mouth',[6,7,8],450),(torso,'Armour and elbows',[1,0,3],480)]:
        rows=[('Masters     /     '+'    ·    '.join('%02d'%no+(' mirrored' if no==0 else '') for no in refs),
               join([reference(no,width,no==0) for no in refs],3))]
        renders=[[fun(p,a) for a in [0,40,90]] for p in paths]
        for j,mode in enumerate(('Colour','Clay')):
            for name,pics in zip(['v4','5a','New Sorpigal peasant'],renders):
                rows.append((mode+'     /     '+name,join([im[j] for im in pics],3)))
        table('Druidess     /     '+title,'Front    ·    40°    ·    profile        /        Standing, same camera scale and lighting for the three models',rows,fun.__name__)
        print(fun.__name__,flush=True)
    table('Druidess     /     Distance check','5a at equal magnification    ·    LOD0, LOD1 and LOD2',
          [(f'LOD{l}',join([head(new,a,l)[0] for a in [0,40,90]],3)) for l in range(3)],'levels')

def limbs():
    x=np.load(cache/'new_skin.npy',mmap_mode='r')
    spans=json.loads((cache/'spans.json').read_text())
    rows=[]
    parts=[('Standing     /     front, side and back',[('Standing',0,i) for i in [0,90,180]]),
           ('Deepest bend     /     Walking 37, Attack 9, Cast 23, Hit 30',
            [('Walking',37,-34),('Attack',9,40),('Cast',23,20),('Hit',30,-38)]),
           ('Opposite swing and recovery     /     Walking 12, Attack 42, Cast 50, Hit 12',
            [('Walking',12,34),('Attack',42,68),('Cast',50,60),('Hit',12,10)])]
    arms=part('Armlet','Arm','Hand','Bracer','Nail')
    for label,group in parts:
        for path in [v4,new]:
            row=[]
            for key,frame,ang in group:
                a=x[spans[key][0]+frame,arms]/1000
                center=(a.max(0)+a.min(0))/2
                dims=np.ptp(camera(a,ang,center)[0][:,:2],axis=0)
                span=max(.67,max(dims)*1.12)
                if key=='Standing':
                    span=.775
                    center=np.array([0,0,1.08])
                size=600 if key=='Standing' else 450
                row.append(render(path,ang,center,span,(size,size),key=key,frame=frame)[0])
            rows.append((('v4' if path==v4 else '5a')+'     /     '+label,join(row,len(row))))
        print(label,flush=True)
    table('Druidess     /     Arms','Matched poses    ·    sample numbers at 60 Hz    ·    v4 above 5a',rows,'arms')

if __name__=='__main__':
    if 'arms' in sys.argv:limbs()
    else:reviews()
