"""Sample the candidate's actual skin at every 60 Hz key, including all source half frames."""
from sculpt5 import *
from scipy.sparse import csr_matrix

def evaluate(path):
    model=Model(Glb(path))
    # GLB space -> project space.
    axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    data=np.load(cache/'level0.npz') if path==new else None
    coords=base if path==v4 else data['v']
    weights=csr_matrix(W if path==v4 else data['w'])
    matrices=[]
    spans={}
    for name in roles:
        times=model.clip_times(name)
        assert np.allclose(times,np.arange(len(times))/60)
        first=len(matrices)
        matrices.extend(model.world(model.sample(name,t))[model.joints] for t in times)
        spans[name]=[first,len(matrices)]
    assert len(matrices)==713
    matrices=np.array(matrices)
    joints=matrices[:,:,:3,3]@axes.T*1000
    tf=matrices@model.inverse_binds
    x=np.empty((len(joints),len(coords),3),'f')
    for f,mat in enumerate(tf):
        a=weights@mat[:,:3].reshape(-1,12)
        x[f]=(np.einsum('vij,vj->vi',a.reshape(-1,3,4),np.c_[coords@axes,np.full(len(coords),1000)]))@axes.T
    label='old' if path==v4 else 'new'
    np.save(cache/(label+'_skin.npy'),x)
    np.save(cache/(label+'_joints.npy'),joints)
    (cache/'spans.json').write_text(json.dumps(spans))
    if path==new:
        for l in [1,2,3]:
            far=np.load(cache/f'level{l}.npz')
            mask=(far['v']!=coords).any(1)|(far['w']!=data['w']).any(1)
            matrices=far['w'][mask]@tf.reshape(len(tf),len(W.T),16).transpose(1,0,2).reshape(len(W.T),-1)
            y=x.copy()
            y[:,mask]=np.einsum('vftj,vj->fvt',matrices.reshape(mask.sum(),-1,4,4),
                               np.c_[far['v'][mask]@axes,np.full(mask.sum(),1000)])[:,:,:3]@axes.T
            np.save(cache/f'new_skin{l}.npy',y)
        g=Glb(v4)
        for level in range(4):
            ts=[]
            for pr in g.json['meshes'][level]['primitives']:
                a,t,ids=geometry(g,pr)
                ts.append(ids[t])
            np.save(cache/f'tri{level}.npy',np.vstack(ts))
    print(label,x.shape,flush=True)
if __name__=='__main__':
    if not (cache/'old_skin.npy').exists():evaluate(v4)
    evaluate(new)
