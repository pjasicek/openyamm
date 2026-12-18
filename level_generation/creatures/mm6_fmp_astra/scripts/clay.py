"""Two-times oversampled clay review from evaluated vertices, using the fixed bind triangulation."""
import ctypes as C
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
folder=P/'review/s2'
work=P/'work'
surface=np.load(work/'surface.npz')
tri=surface['tri']
tone=surface['tone']
clay=C.CDLL(str(P/'work/clay.so')).drawClay
clay.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
clay.restype=None

labels=surface['tag'].copy()
labels[np.isin(labels,['Hand','Neck','Ear','Brow','Lip','Lash'])]='Face'
labels[labels=='Arm']='Face'
labels[labels=='Sleeve']='Tunic'
_,groups=np.unique(labels,return_inverse=True)
_,corners=np.unique(tri+groups[:,None]*100000,return_inverse=True)
corners=corners.reshape(tri.shape)
# Keep Blender's split normals on the rigid skull. Averaging one unit normal per
# triangle overweights the short nose rows where they fan out into the cheeks.
skull=(tri.max(1)<json.loads((work/'sections.json').read_text())['head']) & ~np.isin(surface['tag'],['Ponytail','Tail end'])
skull_vertices=np.unique(tri[skull])
bind=surface['v'][skull_vertices]
rest=bind-bind.mean(0)
split=surface['normals'][skull]

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def render(V,angle=0,w=300,h=510,center=(0,0,.81),span=1.89,eye=176/105.6564,distance=3.45,up=(0,0,1),direction=None,mask=None):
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
    N=unit(N)[corners]
    u,_,vt=np.linalg.svd(rest.T@V[skull_vertices])
    N[skull]=split@(u@vt)
    light=np.maximum(0,N@unit(.65*front-.52*U+.62*Z))
    rim=np.maximum(0,N@unit(-.66*front+.74*U+.38*Z))
    fill=np.maximum(0,N@front)
    g=(52+122*light+56*rim**2+41*fill)*(tone[:,None]/.42)**.38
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

def frame(role,f,suffix='_skin'):
    a=np.load(work/(role+suffix+'.npy'),mmap_mode='r')
    return a[round(2*f)]/1000
if __name__=='__main__':
    import sys
    for s in sys.argv[1:]:
        name,f=s.split(':')
        q=frame(name,float(f))
        pic=Image.new('RGB',(1400,690))
        for i,ang in enumerate([0,107,200]):
            center=[0,0,.98] if name!='Dead' else [0,.16,.17]
            pic.paste(render(q,ang,466,690,center,2.1,distance=4)[0],(466*i,0))
        pic.save(work/(name+f+'.png'))
