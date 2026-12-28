"""Work in millimetres, glTF axes (+Y up, +Z forward)."""
from pathlib import Path
import numpy as np
import sys
P = Path(__file__).resolve().parents[1]
C = P.parent
ROOT = C.parents[1]
# Claude round: own intermediates and boards. Astra's state stays in work/ and review/stopB3 (scripts: work/scripts_astra).
import os
W = P/'work/claude'
OUT = P/'review/claude'/os.environ.get('STOP','stopA')
MODEL = Path(os.environ.get('MODEL',str(W/'clay.glb')))
sys.path.insert(0,str(C/'opus_wave/motion_trace'))
from fk import G, qm
A = np.array
X,Y,Z = np.eye(3)
SIDES = (('R',-1),('L',1))

def unit(v):
    return v / np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))

def frame(x,y):
    z=unit(np.cross(x,y))
    return np.stack((np.cross(unit(y),z),unit(y),z),axis=-1)

def channels(g,clip,t,linear=False):
    from scipy.spatial.transform import Rotation, Slerp
    from scipy.interpolate import PchipInterpolator
    a=next(a for a in g.j['animations'] if a['name'].lower()==clip.lower())
    pose={}
    for c in a['channels']:
        q=a['samplers'][c['sampler']]
        at=g.acc(q['input'])[:,0]
        v=g.acc(q['output']).astype(float)
        path=c['target']['path']
        ts=np.clip(at[0]+t*(at[-1]-at[0]),at[0],at[-1])
        if len(at)==1:
            val=np.repeat(v,len(t),axis=0)
        elif path=='rotation':
            val=Slerp(at,Rotation.from_quat(v))(ts).as_quat()
        elif linear:
            val=np.column_stack([np.interp(ts,at,z) for z in v.T])
        else:
            val=PchipInterpolator(at,v)(ts)
        pose[c['target']['node'],path]=val
    world={}
    def one(i):
        if i not in world:
            node=g.n[i]
            mat=np.tile(np.eye(4),(len(t),1,1))
            if 'matrix' in node:
                mat[:]=A(node['matrix']).reshape(4,4).T
            else:
                mat[:,:3,3]=pose.get((i,'translation'),node.get('translation',[0,0,0]))
                mat[:,:3,:3]=qm(A(pose.get((i,'rotation'),node.get('rotation',[0,0,0,1.]))))
                mat[:,:3,:3]*=A(pose.get((i,'scale'),node.get('scale',[1.,1,1])))[...,None,:]
            world[i]=one(g.par[i])@mat if i in g.par else mat
        return world[i]
    return {n.get('name'):one(i) for i,n in enumerate(g.n)}
