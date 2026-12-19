"""Shared units for retargeting. All solves use Blender axes and millimetres."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation
from grip import unit
from poses_source import roles,sides,digits,full

P=Path(__file__).resolve().parents[1]
work=P/'work'
review=P/'review/s2'
review.mkdir(exist_ok=True)
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
I=np.eye(3)
def rot(v):return Rotation.from_rotvec(v).as_matrix()
def log(R):return Rotation.from_matrix(R).as_rotvec()
def blend(a,b,t):return rot(t*log(b@a.T))@a
def swing(a,b):
    a,b=unit(a),unit(b)
    return Rotation.from_quat(np.r_[np.cross(a,b),1+a@b]).as_matrix()
def ease(v):
    u=np.clip(v,0,1)
    return u*u*(3-2*u)
def mix(a,b,t):return a+(b-a)*t

def trans(t):return t.swapaxes(-1,-2)
def mv(a,b):return np.einsum('...ij,...j->...i',a,b)
def dot(a,b):return np.sum(a*b,axis=-1)
def mag(v):return np.linalg.norm(v,axis=-1)
surf=np.load(work/'surface.npz')
V,T,tags=surf['v'].astype(float),surf['tri'],surf['tags']
paths=json.loads((work/'rings.json').read_text())
nails=json.loads((work/'nails.json').read_text())
sections=json.loads((work/'sections.json').read_text())
arm0=sections['arms']
size=(len(V)-arm0)//2
h=unit(np.array([.52,-.395,-.83]))
normal=unit(np.cross(h,[.65,.70,.08]))
basis=np.array([np.cross(normal,h),normal,h]).T
hands=[np.diag([1-2*s,1,1])@basis for s in range(2)]
