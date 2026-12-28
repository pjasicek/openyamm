from pathlib import Path
import numpy as np,sys,os
from functools import lru_cache
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=P/'review'/os.environ.get('M438_REVIEW','stopB2')
sys.path.insert(0,str(P.parent/'opus_wave/motion_trace'))
from fk import G
C=np.array([[1,0,0],[0,0,-1],[0,1,0]])
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-10)
E=P/'export'
g=G('',E/'mm7_m438.glb')
prop=G('',E/'mm7_m438_forearm_astra.glb')
reader=g
level=int(os.environ.get('M438_LOD',0))
textured='images' in g.j
@lru_cache(None)
def geometry(model):
    prims=model.j['meshes'][level]['primitives']
    if not textured:
        prim=prims[0]
        return ({key:model.acc(a) for key,a in prim['attributes'].items()},
                model.acc(prim['indices']).reshape(-1,3).astype(int))
    # Join UV splits for the motion probes, checking every exported corner before using its source index.
    src=np.load(W/((('Body' if model==g else 'Arm')+str(level) if level else 'body' if model==g else 'club')+'.npz'))
    v=src['v'];f=src['f']
    data={'part':src['part'],'COLOR_0':src['c'] if not level else np.full_like(v,.4),
          'uv':np.empty((len(f),3,2)),'mat':np.full(len(f),-1)}
    for j,prim in enumerate(prims):
        attr=prim['attributes']
        ids=model.acc(prim['indices']).reshape(-1,3)
        mat=prim['material']
        key=model.j['materials'][mat]['name'].split('_')[0]
        which=np.arange(len(f)) if level else np.load(W/'frozen'/(key+'.npz'))['fid']
        data['mat'][which]=mat
        data['uv'][which]=model.acc(attr['TEXCOORD_0'])[ids]
        for k,acc in attr.items():
            if k=='TEXCOORD_0':continue
            buffer=model.acc(acc)
            if k not in data:data[k]=np.zeros((len(v),buffer.shape[1]),buffer.dtype)
            data[k][f[which]]=buffer[ids]
            assert np.array_equal(data[k][f[which]],buffer[ids])
    assert (data['mat']>=0).all() and np.allclose(data['POSITION'],v@C,atol=1.e-6)
    return data,f
a,f=geometry(g);b,h=geometry(prop)
n=len(a['POSITION']);tri=np.ascontiguousarray(np.vstack([f,h+n]),'i4')
colors=np.vstack([a['COLOR_0'],b['COLOR_0']])
parts=np.concatenate([q['part'] for q in (a,b)]) if textured else np.concatenate([np.load(W/(s+'.npz'))['part'] for s in ['body','club']])
sk=g.j['skins'][0]
ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
bone=[g.n[i]['name'] for i in sk['joints']]
labels=[k['name'] for k in g.j['animations']]
J=a['JOINTS_0'];weights=a['WEIGHTS_0']
dom=np.array(bone)[J[np.arange(n),weights.argmax(1)]]
@lru_cache(None)
def frames(label):return reader.world(label)
def pose(label,i,look=None):
    t,m=frames(label)
    M=np.stack([m[k][i] for k in bone])
    if look:
        R,half=look
        neck,head=[bone.index('B_'+k) for k in ['Neck','Head']]
        M[neck,:3,:3]=half@M[neck,:3,:3]
        M[head,:3,:3]=R@M[head,:3,:3]
        M[head,:3,3]=M[neck,:3,3]+half@(M[head,:3,3]-M[neck,:3,3])
    mat=M@ib
    A=np.einsum('ij,ijkl->ikl',weights,mat[J,:,:])
    B=m['Sword'][i]
    v=np.vstack([(A[:,:3,:3]@a['POSITION'][:,:,None])[:,:,0]+A[:,:3,3],b['POSITION']@B[:3,:3].T+B[:3,3]])@C.T
    normal=unit(np.vstack([(A[:,:3,:3]@a['NORMAL'][:,:,None])[:,:,0],b['NORMAL']@B[:3,:3].T])@C.T)
    return v,normal
def point(label,key,i):return frames(label)[1][key][i,:3,3]@C.T
