"""Two-times oversampled clay review from evaluated vertices, using the fixed bind triangulation."""
import ctypes as C
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
folder=P/'review'
surface=np.load(P/'work/bound.npz')
tri=surface['tri']
tone=surface['tone']
clay=C.CDLL(str(P/'work/clay.so')).drawClay
clay.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
clay.restype=None

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def render(V,angle=0,w=300,h=510,center=(0,0,.81),span=1.89,eye=1.55,distance=3.45,up=(0,0,1),direction=None):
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
    N=np.zeros_like(V)
    for k in range(3): np.add.at(N,tri[:,k],n)
    N=unit(N)
    light=np.maximum(0,N@unit(.65*front-.52*U+.62*Z))
    rim=np.maximum(0,N@unit(-.66*front+.74*U+.38*Z))
    fill=np.maximum(0,N@front)
    g=(58+111*light+56*rim**2+41*fill)[tri]*(tone[:,None]/.42)**.38
    p=np.ascontiguousarray(np.dstack((Q[tri]*[2,2,1],g)),np.float32)
    img=np.zeros((h*2,w*2),np.float32)
    z=np.full_like(img,20.)
    clay(w*2,h*2,img.ctypes.data,z.ctypes.data,len(tri),p.ctypes.data)
    # A shallow depth neighbourhood emphasizes folds and finger separations.
    for size in (4,13):
        for d in (-size,size):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                img-=np.clip(gap*500,0,5)*(gap<.17)
    pix=np.where(z[:,:,None]<19,img[:,:,None]*[1,.99,.97],[46,51,59])
    return Image.fromarray(np.uint8(np.clip(pix,0,255))).resize((w,h),Image.Resampling.LANCZOS),project
