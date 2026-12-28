"""Cull backfaces, depth test and interpolate per-pixel normals on the exported skin."""
from common import *
import common,sys
from PIL import Image,ImageDraw,ImageFilter
g,pose,F,color=read()
common.g=g
parts=np.r_[np.load(W/'tags.npy'),np.repeat('club',len(cv))]
cache={}
shader=None
if g.j.get('images'):
    from shade import Shader
    R=P/'review/stop_b'
    shader=Shader(g,0)
def level(which,debug=None):
    global pose,F,color,shader
    _,pose,F,color=read(model,which)
    shader=Shader(g,which,debug)
def frame(c,u,look=None):
    if c not in cache:cache[c]=g.world(c)
    t,w=cache[c];i=np.argmin(abs(t-u*t[-1]))
    world={k:v[i] for k,v in w.items()}
    if look:world=turn(world,*look)
    return (*pose(world),world)
def shot(fr,az=0,el=4,y=.70,H=1.53,size=(310,385),target=None,only=None,ss=1,eye=False):
    v,n,w=fr
    U=ry(az)@rx(-el)
    if target is None:target=[0,y,0]
    v=(v-target)@U
    n=n@U
    width,height=[s*ss for s in size]
    p=v[:,:2]*(height/H)
    if eye:p*=2.0/(2.0-v[:,2:])
    p=p+[width/2,height/2]
    faces=F if only is None else F[np.isin(parts[F[:,0]],only)]
    a,b,c=p[faces].transpose(1,0,2);b=b-a;c=c-a
    det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
    lo=np.maximum(0,np.ceil(p[faces].min(1))).astype(int)
    hi=np.minimum([width-1,height-1],p[faces].max(1)).astype(int)
    dx,dy=(hi-lo+1).T
    ids=np.where((det>1e-8)&(dx>0)&(dy>0))[0]
    depth=np.full(width*height,-9.)
    img=np.full((width*height,3),[196,202,206],dtype=np.float32)
    for block in np.split(ids,np.flatnonzero(np.diff(np.cumsum(dx[ids]*dy[ids])//480000))+1):
        m=dx[block]*dy[block];i=np.repeat(block,m)
        j=np.arange(len(i))-np.repeat(np.cumsum(m)-m,m)
        x=lo[i,0]+j%dx[i];yy=lo[i,1]+j//dx[i]
        xx=x-a[i,0];yv=yy-a[i,1]
        l=(xx*c[i,1]-yv*c[i,0])/det[i];r=(yv*b[i,0]-xx*b[i,1])/det[i]
        ok=(l>=0)&(r>=0)&(l+r<=1);ix=yy[ok]*width+x[ok];q=faces[i[ok]]
        bary=np.stack([1-l[ok]-r[ok],l[ok],r[ok]],axis=1)
        z=(v[q,2]*bary).sum(1)
        np.maximum.at(depth,ix,z);use=depth[ix]==z
        norm=unit(np.einsum('va,vab->vb',bary[use],n[q[use]]))
        rgb=color[q[use,0]]
        if shader:
            rgb,norm=shader.sample(v,norm,q[use],bary[use])
            if shader.shadow:
                img[ix[use]]=36
                continue
        light=.36+.70*np.maximum(norm@unit([-.58,.85,.66]),0)+.17*np.maximum(norm@unit([1,.3,-.25]),0)+.11*norm[:,1]
        lit=rgb*light[:,None]+(.001 if shader else .025)*np.maximum(norm@unit([-.4,.45,1]),0)[:,None]**18
        img[ix[use]]=np.power(np.clip(lit,0,1),1/2.2)*255
    z=depth.reshape(height,width)
    shade=np.zeros_like(z)
    for r in (.005,.018,.042):
        u=max(1,int(r*height/H))
        for axis in (0,1):
            for d in (-u,u):
                dz=np.roll(z,d,axis)-z
                shade+=np.clip(dz/r-.65,0,1)*np.clip(1.-dz/.11,0,1)
    img*=np.exp(-.068*shade.ravel()[:,None])
    im=Image.fromarray(img.reshape(height,width,3)[::-1].astype('uint8'))
    return im.resize(size,Image.Resampling.LANCZOS)
def grid(imgs,cols,file=None):
    x,y=imgs[0].size
    sheet=Image.new('RGB',(x*cols,y*((len(imgs)+cols-1)//cols)),(196,202,206))
    for k,img in enumerate(imgs):sheet.paste(img,(k%cols*x,k//cols*y))
    if file:sheet.save(R/(file+'.jpg'),quality=95,subsampling=0)
    return sheet
def strip(c):
    fall=c in ('Death','Dead')
    ts=np.linspace(0,1,8)
    if c=='Attack':ts=np.array([0,8,13,17,20,24,31,42])/45
    frames=[frame(c,u) for u in ts]
    block=[]
    for az in (0,-90):
        for i,fr in enumerate(frames):
            im=shot(fr,az,6,.76 if not fall else .61,2.18 if c.startswith(('Attack','Try','Hit')) else 1.72,(380 if fall or c.startswith(('Try','Attack','Jog')) else 310,352),target=[0,(.93 if c in ("Hit","Attack") else .68) if not fall else .64,0.045 if c.startswith(('Attack','Try')) else -.29 if fall else .10])
            ImageDraw.Draw(im).text((5,4),str(round(ts[i]*float(cache[c][0][-1]),3)),fill='#344557')
            block.append(im)
    grid(block,len(ts),c)
if __name__=='__main__':
    for c in sys.argv[1:]:
        if c=='preview':
            fr=frame('Standing',0)
            grid([shot(fr,az,4,.65,1.45,(398,550),ss=2) for az in (0,-45,-90,180)],4,'painted' if shader else 'clay')
            grid([shot(fr,az,2,1.05,.61,(444,532),target=[0,1.044,.014],ss=2) for az in (0,-40,-90,-135,180)],5,'head')
        else:strip(c)
