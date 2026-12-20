"""Clay review using the pfem depth rasterizer and Blender's actual split normals."""
from study import *
import ctypes as ct
from PIL import ImageFont
W=P/'work'
out=P/'review'
surface=np.load(W/'surface.npz')
V,T,N,tone=[surface[k] for k in ('v','tri','n','tone')]
tags=surface['tags']
info=json.loads((W/'mesh.json').read_text())
marks=info['marks']
raster=ct.CDLL(str(W/'clay.so')).drawClay
raster.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
raster.restype=None

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)

def basis(az,el=0):
    a,e=np.radians([az,el])
    u=np.array([np.cos(a),np.sin(a),0])
    d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    return np.array([u,-np.cross(d,u),-d])

def project(v,b,origin,distance=0):
    q=(v-origin)@b.T
    if distance: q[:,:2]*=distance/(distance+q[:,2:])
    return q

def normals(v,t):
    a,b,c=v[t].transpose(1,0,2)
    n=np.zeros_like(v)
    raw=unit(np.cross(b-a,c-a))
    for k in t.T: np.add.at(n,k,raw)
    return unit(n)[t]

def draw(q,t,w,h,ss=1,light=None):
    if light is None: light=np.ones_like(t)
    data=np.ascontiguousarray(np.dstack((q[t]*[ss,ss,1],light)),np.float32)
    img=np.zeros((ss*h,ss*w),np.float32)
    z=np.full_like(img,1e5)
    raster(ss*w,ss*h,img.ctypes.data,z.ctypes.data,len(t),data.ctypes.data)
    return img,z

def render(q,b,w,h,t=T,n=N,grey=tone,ss=2):
    u,down,back=b
    key=-.79*back-.52*u-.75*down
    key=unit(key)
    diff=np.clip((n@key+.15)/1.15,0,1)
    fill=np.maximum(0,n@-back)
    rim=np.maximum(0,n@unit(.65*back+.7*u-.45*down))
    light=49+123*diff+46*fill+105*rim**2+14*np.maximum(0,n@unit(key-back))**20
    img,z=draw(q,t,w,h,ss,light*(np.asarray(grey)[:,None]/.435)**.45)
    # Screen space contact shadows from neighbouring depth samples.
    for size in (2,7,18):
        for d in (-size*ss,size*ss):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                img-=np.clip(gap*1.1,0,4)*(gap<130)
    col=np.where((z<1e5)[:,:,None],img[:,:,None]*[1,.976,.935],[43,51,61])
    return Image.fromarray(np.uint8(np.clip(col,0,255))).resize((w,h),Image.Resampling.LANCZOS),z

def master(i):
    return Image.open(next((P/'references_hd').glob(f'{i:02d}_*.png'))).convert('RGBA')

# Azimuth, elevation, pixels/mm, centre line and row of the crown.
cams={6:(-.79,3.04,3.675,627.5,44,0),7:(-25.17,1.21,2.867,702.7,109.4,.037),
      9:(180,-5.94,2.706,627,49.5,0),10:(-84.34,3.28,3.236,688.3,65.8,.367)}
def bust(i):
    az,el,scale,x,y,inv=cams[i]
    b=basis(az,el)
    q=(V-[0,-2.76,1750])@b.T
    q[:,1]-=130
    q[:,:2]*=scale/(1+inv*q[:,2:]*.001)
    q[:,:2]+=[x,y+130*scale]
    return q,b
