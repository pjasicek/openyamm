"""Projection cameras, metres in the frozen bind pose."""
import numpy as np,sys,ctypes
from pathlib import Path
from PIL import Image
from scipy.spatial.transform import Rotation
import fast
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=P/'review/stopB'
q=np.load(W/'surface0.npz')
bind,tri,normals,labels,club,colors=[q[k] for k in ['v','f','n','labels','gear','colors']]
tri=tri.astype('i')
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
raster=ctypes.CDLL(str(W/'raster.so')).projectFaces
raster.argtypes=[ctypes.c_int,ctypes.c_int]+[ctypes.c_void_p]*5+[ctypes.c_bool]
raster.restype=None
sets={}
def row(sheet,mask,c,span,views):
    for az,el in views:sets.setdefault(sheet,[]).append((mask,np.array(c),span,az,el))
row('portrait',~club,(0,-.038,1.607),.37,[(0,0),(-90,0),(90,0),(180,0)])
row('cloth',~club,(0,0,1.144),.939,[(0,0),(180,0)])
row('cloth',~club,(0,0,.54),1.127,[(0,0),(180,0)])
row('hand',club,(0,0,-.217),.671,[(0,0),(180,0)])
row('hand',~club,(.16,-.317,1.036),.232,[(33,27)])
row('hand',~club,(-.17,-.318,1.095),.192,[(-36,32)])
if __name__=='__main__':
    for name,tiles in sets.items():
        w=640
        im=Image.new('RGB',(2*w,2*w))
        for k,(mask,c,span,az,el) in enumerate(tiles):
            a=fast.draw(bind,tri[mask],colors[mask],az,el,c,span,w,ss=2,N=normals,bg=np.array([.037,.066,.103],'f'))
            im.paste(Image.fromarray((a*255).astype('u1')),((k%2)*w,k//2*w))
        im.save(W/'s4'/(name+'_guide.png'))
