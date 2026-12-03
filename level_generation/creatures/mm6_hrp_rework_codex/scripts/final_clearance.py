"""Evaluate the final settling correction using decoded float32 keys and the exact posed two-arm gate."""
from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared/floor'),str(P.parent/'claude_shared')]
from glb_pose import Model,Glb
from detached_parts_audit import closest_on_triangles
code=(P/'scripts/arm_hand_gate.py').read_text();exec(code[code.index('def exact_depth('):code.index('def inside_depth(')])
src=P/'export/mm6_hrp.glb';g=Glb(src);m=Model(g);names=[n['name'] for n in g.json['nodes']];jn=np.array([names[j] for j in m.joints]);tri=[];dom=[];off=0
for prim in m.primitives:
    tri.extend(prim['triangles']+off);off+=len(prim['positions'])
    dom.extend(jn[prim['joints'][np.arange(len(prim['joints'])),prim['weights'].argmax(1)]])
tris=np.array(tri);dom=np.array(dom);sides=[]
for s in ('L','R'):
    tested=np.char.startswith(dom,s+'ForeArm')|np.char.startswith(dom,s+'Hand')|np.char.startswith(dom,s+'Finger')
    owned=tested|np.char.startswith(dom,s+'Shoulder')|np.char.startswith(dom,s+'Arm')
    sides.append((np.where(tested)[0],np.where(~owned[tris].any(1))[0]))
j=names.index('LArm');anim=g.json['animations'][m.clips['Death']];sam=next(anim['samplers'][c['sampler']] for c in anim['channels'] if c['target']==dict(node=j,path='rotation'));ts=g.accessor(sam['input']).ravel()
a=g.json['accessors'][sam['output']];bv=g.json['bufferViews'][a['bufferView']];assert a['componentType']==5126 and bv.get('byteStride',16)==16
keys=np.ndarray((a['count'],4),dtype='<f4',buffer=g.bin,offset=a.get('byteOffset',0)+bv.get('byteOffset',0));original=keys.copy()
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
env=smooth((ts-1.42)/.12)*smooth((1.855-ts)/.13)
def set_arc(q):
    rot=(R.from_rotvec(env[:,None]*q)*R.from_quat(original)).as_quat()
    # Copy untouched original keys byte-exact (including signs outside the envelope).
    same=np.einsum('ij,ij->i',rot,original)<0;rot[same]*=-1
    keys[:]=np.where(env[:,None]>0,rot,original).astype('f4')
frames=np.arange(0,1.875+1e-6,1/48)
def depth(i):
    w=m.world(m.sample('Death',frames[i]));x=np.concatenate([v for v,tr in m.skinned_positions(w)])
    return max(exact_depth(x[ids],x,faces).max() for ids,faces in sides)
indices=np.flatnonzero((frames>=1.40)&(frames<=1.875))
base=np.array([depth(i) for i in indices]);order=indices[np.argsort(-base)]
def score(q,limit):
    set_arc(q);maximum=0.;summed=0.
    for i in order:
        e=depth(i);maximum=max(maximum,e);summed+=e
        if maximum>limit:return maximum
    return maximum+summed/len(indices)*.12+.00006*np.linalg.norm(q)
zero=np.zeros(3);best=(score(zero,1.),zero);start=best[0]
n=28;k=np.arange(n)+.5;z=1-2*k/n;phi=k*2.39996323
axes=np.r_[np.eye(3),-np.eye(3),np.c_[np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z]]
for deg in (3,6,9,13,18,24,32,44,55):
    for axis in axes:
        q=axis*np.radians(deg);c=score(q,best[0])
        if c<best[0]:best=c,q
    if best[0]<.002:break
set_arc(best[1])
if best[0]<start*.85:g.write(src)
print(json.dumps(dict(old_cm=100*start,new_cm=100*best[0],angles=np.degrees(best[1]).round(2).tolist())))
