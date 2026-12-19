"""Sample the embedded base colour against the nearest point of the complete LOD0 actor."""
from gate4c import *

folder=W/'faces4d'
results=R/'lods_4d'
folder.mkdir(exist_ok=True)
results.mkdir(exist_ok=True)
face=np.isin(tags,'Face Brow Eye Iris Pupil Lash Lip Moustache'.split())
counts=[3600,1400,1100]
samples=bary(8)
marks=json.loads((W/'mesh.json').read_text())['landmarks']
landmarks={key:cKDTree(v).query(marks[key])[1] for key in ('eye','eye_R','corner','corner_R','whisker_tip','whisker_tip_R','chin')}
prior=Glb(work/actor)

def corners(g,level):
    pr=g.json['meshes'][level]['primitives'][1]
    idx=g.accessor(pr['indices']).astype('i').reshape(-1,3)
    a=pr['attributes']
    return g.accessor(a['POSITION'])[idx]@C.T*1000,g.accessor(a['TEXCOORD_0'])[idx].astype(float)

def active(f):
    return face[(f[:,0]>=0)&head]

def previous(level):
    return np.load(work/f'mesh{counts[level-1]}.npz')

def original_colour(surface):
    ids=surface[...,3].astype(int)
    a=v[t[ids]]
    w=((surface[...,None,:3]-a[...,:1,:])@np.linalg.pinv(a[...,1:,:]-a[...,:1,:])).squeeze(-2)
    b=np.concatenate([1-w.sum(-1,keepdims=True),w],-1)
    xy=np.einsum('...i,...ij->...j',b,uv[ids])
    return np.where(head[ids,None],sample(atlas(0,1),xy),sample(atlas(0,0),xy))[...,:3]

def describe(level,pts,coords,surface,grid=samples):
    expected=original_colour(surface)
    error=sample(atlas(level,1),grid@coords)[...,:3]-expected
    delta=np.sqrt((error**2).mean((1,2)))
    per_point=np.sqrt((error**2).mean(-1))
    landmark_mm={k:float(np.min(np.linalg.norm(pts-v[i],axis=-1))) for k,i in landmarks.items()}
    return dict(triangles=len(pts),worst=float(delta.max()),p95=float(np.percentile(delta,95)),mean=float(delta.mean()),
                worst_sample=float(per_point.max()),p95_sample=float(np.percentile(per_point,95)),landmark_mm=landmark_mm)

if __name__=='__main__':
    q=dict(samples=samples,audit=bary(10),v=v)
    for level in [1,2,3]:
        q[f'b{level}']=corners(base,level)[0]
        q[f'c{level}']=corners(prior,level)[0][active(previous(level)['faces'])]
    np.savez(folder/'queries.npz',**q)
