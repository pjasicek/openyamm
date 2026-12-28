"""Neutral clay, actual triangles. Adapted from the pfem depth pass."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ctypes as ct
P=Path(__file__).resolve().parents[1]
from fk import FINAL
OUT=P/('review/stop_b' if FINAL else 'review/stop_a')
OUT.mkdir(exist_ok=True)
g=np.load(P/'work/rig.npz')
V,T=g['v'],g['f']
C={'Eye':.635,'Pupil':.015,'Iris':.13,'Limbus':.043,'Lash':.03,'Lip':.32,'Hair':.62,'Brow':.189,
   'Edge':.85,'Collar':.86,'Vest':.22,'Trousers':.19,'Flap':.26,'Pocket':.23,'Guard':.15,'Wrap':.11,
   'Tooth':.78,'Pin':.75,'Tab':.14,'Pouch':.14,'Cord':.085,'Feather':.36,'Fletch':.29,'String':.72,
   'wrap':.09,'wood':.21,'horn':.32,'riser':.12,'fletch':.30,'bronze':.82,'copper':.5,'shaft':.23}
tone=np.array([C.get(x,.47) for x in g['mats']])[g['mat']]
active=~np.isin(g['parts'][g['part']][T[:,0]],['Arrow.live'])
raster=ct.CDLL(str(P.parent/'mm7_m322_astra/work/clay.so')).drawClay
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

from shading import finish
materials=g['mats'][g['mat']]
def normals(v,t):
    a,b,c=v[t].transpose(1,0,2)
    n=np.zeros_like(v)
    raw=unit(np.cross(b-a,c-a))
    for k in t.T: np.add.at(n,k,raw)
    return finish(unit(n),t,materials)[t]

def draw(q,t,w,h,ss=1,light=None):
    if light is None: light=np.ones_like(t)
    data=np.ascontiguousarray(np.dstack((q[t]*[ss,ss,1],light)),np.float32)
    img=np.zeros((ss*h,ss*w),np.float32)
    z=np.full_like(img,1e5)
    raster(ss*w,ss*h,img.ctypes.data,z.ctypes.data,len(t),data.ctypes.data)
    return img,z


def render(v,az=0,w=290,h=360,center=(0,0,.92),span=2.10,el=0,ss=1,visible=None,black=False):
    if FINAL and not black:
        from studio import photo
        return photo(v,az,w,h,center,span,el,ss,visible)
    b=basis(az,el)
    q=project(v,b,center)
    q=q*(h/span)+[w/2,h/2,0]
    t=T
    a,c,d=q[t].transpose(1,0,2)
    face=(c[:,0]-a[:,0])*(d[:,1]-a[:,1])<(c[:,1]-a[:,1])*(d[:,0]-a[:,0])
    if visible is not None: face &= visible
    u,down,back=b
    key=unit(-.79*back-.52*u-.75*down)
    n=normals(v,t)[face]
    diff=np.clip((n@key+.15)/1.15,0,1)
    fill=np.maximum(0,n@-back)
    rim=np.maximum(0,n@unit(.65*back+.7*u-.45*down))
    light=58+110*diff+46*fill+108*rim**2+14*np.maximum(0,n@unit(key-back))**20
    img,z=draw(q,t[face],w,h,ss,light*(tone[face,None]/.435)**.47)
    for size in (2,6,16):
        for d in (-size*ss,size*ss):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                if ss>=3:
                    # On the large portraits a binary depth threshold draws contour lines.
                    slope=gap/size
                    img-=4*np.clip(slope-.14,0,1)*np.clip(4-slope,0,1)
                else:
                    img-=np.where((gap>size*.3)&(gap<size*4),5,0)
    out=np.where(z>1e4,230 if black else 89,14 if black else img)
    return Image.fromarray(out.clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
def sheet(ims,cols,names=(),mode='RGB' if FINAL else 'L'):
    w,h=ims[0].size
    canvas=Image.new(mode,(w*cols,h*((len(ims)+cols-1)//cols)),89)
    dr=ImageDraw.Draw(canvas)
    for i,im in enumerate(ims):
        x=i%cols*w;y=i//cols*h
        canvas.paste(im,(x,y))
        if i<len(names): dr.text((x+4,y+4),str(names[i]),fill='white',stroke_width=1,stroke_fill='black')
    return canvas
