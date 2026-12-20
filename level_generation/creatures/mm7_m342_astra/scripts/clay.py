"""Two-times oversampled clay review from evaluated vertices, using the fixed bind triangulation."""
import ctypes as C
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
folder=P/'review'
work=P/'work'
surface=np.load(work/'surface.npz')
tri=surface['tri']
from materials import shades
def lighting(surface,path):
    tri=surface['tri']
    tags=surface['tags']
    visibility=np.load(path/"visibility.npy")[tri]
    tone=np.array([shades.get(t,.48) for t in tags])
    # Blend adjacent clays across the shared vertices at the hairline.
    shade=np.repeat(tone[:,None],3,1)
    hairline=np.isin(tags,['Hair','Face','Neck','Ear'])
    corners=tri[hairline].ravel()
    mean=np.bincount(corners,weights=shade[hairline].ravel())/np.maximum(np.bincount(corners),1)
    shade[hairline]=.54*shade[hairline]+.46*mean[tri[hairline]]
    return tri,shade,visibility,tags=='Hair',np.isin(tags,['Eye','Iris','Pupil','Brass','Hoop','Grommet'])
bind=lighting(surface,work)
clay=C.CDLL(str(P/'work/clay.so')).drawClay
clay.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
clay.restype=None


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def photo(v,angle,w,h,center,span,pitch=0,distance=0,mesh=None,normals=None,mask=None,up=(0,0,1),roll=0,study=bind):
    a,t=np.radians([angle,pitch])
    front=np.array([np.sin(a)*np.cos(t),-np.cos(a)*np.cos(t),np.sin(t)])
    u=unit(np.cross(up,front))
    vertical=np.cross(front,u)
    r=np.radians(roll)
    u,vertical=u*np.cos(r)+vertical*np.sin(r),vertical*np.cos(r)-u*np.sin(r)
    def project(vertices):
        x,y,d=((np.asarray(vertices)-center)@np.array([u,vertical,-front]).T).T
        s=h/span
        if distance:s=s*distance/(distance+d)
        return np.stack((w/2+x*s,h/2-y*s,3000+d),axis=-1)
    Q=project(v)
    indices,shade,visibility,hair,shine=study
    faces=indices if mesh is None else mesh
    if normals is None:
        a,b,c=v[faces].transpose(1,0,2)
        n=unit(np.cross(b-a,c-a))
        N=np.zeros_like(v,dtype=float)
        for k in range(3):np.add.at(N,faces[:,k],n)
        normals=unit(N)[faces]
    key=np.maximum(0,normals@unit(.65*front-.57*u+.87*vertical))
    rim=np.maximum(0,normals@unit(-.55*front+.78*u+.42*vertical))
    fill=np.maximum(0,normals@front)
    g=67+120*key+90*rim**3+36*fill
    if mesh is None:
        g*=(shade/.48)**.52*visibility
        g[hair]+=48*(np.maximum(0,normals[hair]@unit(front-.43*u+.56*vertical))**9)*visibility[hair]
        g[shine]+=63*np.maximum(0,normals[shine]@unit(front-.23*u+.31*vertical))**40
    p=np.ascontiguousarray(np.dstack((Q[faces]*[2,2,1],g)),np.float32)
    if mask is not None:p=np.ascontiguousarray(p[mask])
    img=np.zeros((h*2,w*2),np.float32)
    z=np.full_like(img,20000)
    clay(w*2,h*2,img.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
    for size in (3,10,26):
        for d in (-size,size):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                img-=np.clip((gap-2*size*span/h)*1950/span,0,5.6)*(gap<170)
    bg=np.array([45,50,57])+np.linspace(-6,9,2*h)[:,None,None]
    pix=np.where(z[:,:,None]<19000,img[:,:,None]*[1,.988,.967],bg)
    pic=Image.fromarray(np.uint8(np.clip(pix,0,255))).resize((w,h),Image.Resampling.LANCZOS)
    return pic,project,(z<19000).reshape(h,2,w,2).sum((1,3))>=2
