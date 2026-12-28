"""Verify the four rigid locks on both skinned levels, from the final primitives."""
import pose as p
from pose import np,fast
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
assert p.final
for level in (0,1):
    p.read(level)
    tri=p.faces[p.labels=='Temple']
    ids,inv=np.unique(p.weld[tri],return_inverse=True)
    t=inv.reshape(-1,3)
    e=fast.edges(t)
    count,labels=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(ids),len(ids))),directed=False)
    assert count==4
    locks=[fast.edges(tri[labels[t[:,0]]==k]) for k in range(count)]
    f=p.faces[np.isin(p.labels,'Skull Ear Hair Underhair'.split())]
    used=np.unique(np.r_[f,tri])
    missed=[]
    low=10000.
    tests=0
    for clip in p.clips:
        time,pose,q,w=p.motion(clip)
        m=np.stack([w[n] for n in p.names],1)@p.ib
        x=np.zeros_like(p.points[:,:3])
        for i in range(len(time)):
            x[used]=np.einsum('vk,vkij,vj->vi',p.weights[used],m[i][p.joints[used]],p.points[used])[:,:3]@p.C.T
            low=min(low,x[tri,2].min()*1000)
            for k,edges in enumerate(locks):
                tests+=1
                if not fast.pierce(x,edges,x,f).any():
                    strand=tri[labels[t[:,0]]==k]
                    if fast.pierce(x,fast.edges(f),x,strand).any():continue
                    distance=fast.nearest(x[np.unique(strand)],x,f)[0]*1000
                    print('Check',clip,i,k,'vertex distances mm',distance.round(2))
                    if distance.min()>0:missed.append((clip,i,k))
    print('LOD',level,tests,'tests, minimum strand floor mm',round(float(low),4),'separated',len(missed),missed[:8])
    assert low>0 and tests==4*414 and not missed
