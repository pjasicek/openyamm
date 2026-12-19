"""Two-times oversampled clay review from evaluated vertices, using the fixed bind triangulation."""
import ctypes as C
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
folder=P/'review/s2'
work=P/'work'
from bind import tris as tri, tags, props, ref
shades=dict(Belt=.19,Arm=.54,Hand=.53,Nail=.61,Face=.52,Window=.25,Eye=.83,Iris=.135,Lash=.12,
    Limbus=.055,Pupil=.023,Crest=.62,Rim=.55,Rivet=.64,Nasal=.48,Collar=.29,Lining=.18,
    Mail=.29,Steel=.53,Trim=.25,Sole=.16,Brass=.58,Shield=.33,Axe=.46)
labels=np.r_[tags.astype('<U16'),np.repeat(props,[len(ref[k+'_f']) for k in props])]
tone=np.array([shades.get(t,.42) for t in labels])
clay=C.CDLL(str(P/'work/clay.so')).drawClay
clay.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
clay.restype=None

# Preserve boundaries between materials and keep steel bevels crisp.
labels[labels=="Hand"]="Arm"
_,groups=np.unique(labels,return_inverse=True)
_,corners=np.unique(tri+groups[:,None]*100000,return_inverse=True)
corners=corners.reshape(tri.shape)

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def render(V,angle=0,w=300,h=510,center=(0,0,.81),span=1.89,eye=176/126.027899,distance=3.45,up=(0,0,1),direction=None,mask=None):
    a=np.deg2rad(angle)
    if direction is None:
        direction=[np.sin(a)*distance,-np.cos(a)*distance,eye-center[2]]
    origin=np.array(center)+direction
    front=unit(np.array(direction))
    U=unit(np.cross(up,front))
    Z=np.cross(front,U)
    def project(q):
        x,y,d=((np.asarray(q)-origin)@np.array([U,Z,-front]).T).T
        s=h*np.linalg.norm(direction)/span/d
        return np.stack((w/2+x*s,h/2-y*s,d),axis=-1)
    Q=project(V)
    assert Q[:,2].min()>0
    a,b,c=V[tri].transpose((1,0,2))
    n=unit(np.cross(b-a,c-a))
    N=np.zeros((corners.max()+1,3))
    for k in range(3): np.add.at(N,corners[:,k],n)
    N=unit(N)
    light=np.maximum(0,N@unit(.65*front-.52*U+.62*Z))
    rim=np.maximum(0,N@unit(-.66*front+.74*U+.38*Z))
    fill=np.maximum(0,N@front)
    g=(52+122*light+56*rim**2+41*fill)[corners]*(tone[:,None]/.42)**.38
    p=np.ascontiguousarray(np.dstack((Q[tri]*[2,2,1],g)),np.float32)
    if mask is not None:p=np.ascontiguousarray(p[mask])
    img=np.zeros((h*2,w*2),np.float32)
    z=np.full_like(img,20.)
    clay(w*2,h*2,img.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
    # A shallow depth neighbourhood emphasizes folds and finger separations.
    for size in (4,13):
        for d in (-size,size):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                img-=np.clip(gap*500,0,5)*(gap<.17)
    bg=np.array([45,50,57])+np.linspace(-5,9,2*h)[:,None,None]
    if center[2]<1.1 and span>1.:
        from PIL import ImageFilter
        plane=V.copy()
        plane[:,2]=0
        shadow=Image.new('L',(2*w,2*h))
        draw=ImageDraw.Draw(shadow)
        ground=project(plane)[:,:2]*2
        for t in tri[V[tri,2].min(1)<.115]:
            draw.polygon([tuple(pt) for pt in ground[t]],fill=18)
        bg=bg-np.array(shadow.filter(ImageFilter.GaussianBlur(radius=6)))[:,:,None]
    pix=np.where(z[:,:,None]<19,img[:,:,None]*[1,.99,.97],bg)
    return Image.fromarray(np.uint8(np.clip(pix,0,255))).resize((w,h),Image.Resampling.LANCZOS),project
