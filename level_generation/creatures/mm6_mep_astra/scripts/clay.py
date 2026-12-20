"""Software clay sheets, adapted from the pmn2 depth raster. Coordinates in metres."""
from inputs import *
import ctypes as ct
draw=ct.CDLL(str(work/'clay.so')).drawClay
draw.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
draw.restype=None
def norm(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def camera(w,h,at,span,angle=0,pitch=0,dist=0,up=(0,0,1),direction=None):
    a,b=np.radians([angle,pitch])
    d=norm(np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)]) if direction is None else np.array(direction,float))
    u=norm(np.cross(up,d))
    z=np.cross(d,u)
    def project(p):
        q=(np.asarray(p)-at)@np.array([u,z,d]).T
        depth=(dist or 5)-q[...,2]
        s=h/span*(dist/depth if dist else 1)
        return np.stack((w/2+q[...,0]*s,h/2-q[...,1]*s,depth),axis=-1)
    return project,np.array([u,z,d])
def render(v,t,size,cam,tone=1,n=None,aa=2):
    project,axes=cam
    w,h=size
    if n is None:
        a,b,c=v[t].transpose((1,0,2))
        fn=norm(np.cross(b-a,c-a))
        normals=np.zeros_like(v)
        for k in range(3):np.add.at(normals,t[:,k],fn)
        n=norm(normals)[t]
    n=n@axes.T
    key=np.maximum(0,n@norm(np.array([-.57,.66,.72])))
    rim=np.maximum(0,n@norm(np.array([.81,.46,-.53])))
    tone=np.asarray(tone)
    if tone.ndim<2:tone=tone.reshape(-1,1)
    g=(61+121*key+52*rim**2+43*np.maximum(0,n[:,:,2]))*tone
    q=project(v)
    p=np.ascontiguousarray(np.dstack((q[t]*[aa,aa,1],g)),np.float32)
    p=p[(p[:,:,2]>.01).all(axis=1)]
    light=np.zeros((h*aa,w*aa),np.float32)
    z=np.full_like(light,20.)
    draw(w*aa,h*aa,light.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
    for s in (2,6,14):
        for d in (-s,s):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                light-=np.clip(gap*2100/s-.85,0,5)*(gap<.15)
    g=np.clip(light,0,255).astype('uint8')
    rgba=Image.merge('RGBA',[Image.fromarray(g)]*3+[Image.fromarray(np.uint8(z<19)*255)])
    return rgba.resize(size,Image.Resampling.LANCZOS)
def bg(im,col='#313944'):
    a=Image.new('RGB',im.size,col)
    a.paste(im,mask=im.getchannel('A'))
    return a
def plate(rows,path):
    h=sum(row[1][0].height+34 for row in rows)
    panel=Image.new('RGB',(max(sum(im.width for im in imgs) for label,imgs in rows),h),'#17212b')
    y=0
    for label,imgs in rows:
        ImageDraw.Draw(panel).text((12,y+6),label,font=font(16),fill='#bfe8e0')
        y+=34
        x=0
        for im in imgs:
            panel.paste(im,(x,y));x+=im.width
        y+=imgs[0].height
    panel.save(path)
