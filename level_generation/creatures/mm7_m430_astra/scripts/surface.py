import pose as p
import numpy as np
from pathlib import Path
for level in range(4):
    p.read(level)
    n=np.vstack([g.acc(i['attributes']['NORMAL']) for g in [p.body,p.knife] for i in g.j['meshes'][level]['primitives']])
    j=np.zeros((len(p.points),4),int);w=np.zeros_like(j,float)
    j[:p.gear],w[:p.gear]=p.joints,p.weights
    v=p.points[:,:3]@p.C.T
    f=p.weld.ravel()[p.faces]
    gear=p.faces[:,0]>=p.gear
    assert np.array_equal(v[p.shared][f],v[p.faces])
    np.savez(p.P/'work'/f'surface{level}.npz',v=v[p.shared],n=n[p.shared]@p.C.T,f=f,labels=p.labels,
             gear=gear,j=j[p.shared],w=w[p.shared],names=p.names,colors=p.colors,cn=n[p.faces]@p.C.T)
    if not level:
        for l in np.unique(p.labels):
            q=v[p.faces[p.labels==l]]
            print(l,len(q),np.round(q.min((0,1)),3),np.round(q.max((0,1)),3))
