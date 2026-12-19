"""Shared units for retargeting. All solves use Blender axes and millimetres."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation
from grip import unit,targets,clearance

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
def label(name):return name.replace('Bip01 ','')
def full(name):return ('Bip01 '+name if name.split()[0] in ('R','L','Pelvis','Spine','Spine1','Spine2','Neck','Head') else name)

surf=np.load(work/'tailored/surface.npz')
V,T,tags=surf['v'],surf['tri'],surf['tags']
paths=json.loads((work/'tailored/rings.json').read_text())
nails=json.loads((work/'tailored/nails.json').read_text())
arm0=paths[0][0][0]-63-22*16
size=(len(V)-arm0)//2
sides=['L','R']
digits=['Thumb','Index','Middle','Ring','Pinky']
hands=[]
h=unit(np.array([.48,-.17,-.86]))
normal=unit(np.cross(h,[.24,.97,-.02]))
basis=np.array([np.cross(normal,h),normal,h]).T
r=json.loads((work/'inputs.json').read_text())['shaft_diameter_mm']/2
handle=np.array([0,-15.06-r,94])
for s in range(2):
    hands.append(np.diag([1-2*s,1,1])@basis)
ref=np.load(work/'reference.npz')
d=ref['axis']
pole=1000*ref['x']
c=1000*ref['center']
butt=c+d*((pole-c)@d).min()
radial=(pole-c)@(I-np.outer(d,d))
blade=-unit(radial[np.linalg.norm(radial,axis=1).argmax()])
# Blade points down local X, shaft along +Z
steel=np.array([blade,np.cross(d,blade),d]).T
prop=(pole-butt)@steel
roles=dict(Standing=51,Walking=30,Walk2=32,Jog=18,Running=15,Fidget=60,Attack=25,Attack2=29,Hit=27,Death=57,Dead=30)
if __name__=='__main__':
    source=Model(Glb(P.parent/'mm9_guard_claude/source/g1/guard1_true.glb'))
    old=Model(Glb(work/'before_install/mm6_gua.glb'))
    core=[j for j in source.order if j in source.joints and 'Finger' not in source.glb.json['nodes'][j]['name']]
    names=[label(source.glb.json['nodes'][j]['name']) for j in core]
    parent=[core.index(source.parent[j]) if source.parent[j]>=0 else -1 for j in core]
    axes=C@source.world({})[core,:3,:3]
    J=[[label(n.get('name','')) for n in old.glb.json['nodes']].index(k) for k in names]
    def pose(p):
        a=C@old.world(p)[J,:3,:]
        a[:,:,3]*=1000
        return a
    data=dict(core=names,parent=parent,axes=axes,rest=pose({}))
    assert len(names)==25
    for name,n in roles.items():
        assert abs(n/30-max(old.clip_times(name)))<.001
        data[name]=np.stack([pose(old.sample(name,t/60)) for t in range(n*2+1)])
    np.savez(work/'source.npz',**data)
    print("Sampled",len(names),"MM9 body and attachment joints across",len(roles),"installed clips.")
