"""Ease the shading across the continuous skin and the larger swept hair planes."""
import numpy as np

def finish(n,f,m):
    ids=np.unique(f[np.isin(m,['Face','Hair','Neck','Vest','Trousers','Foot'])])
    pairs=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    a,b=pairs[np.isin(pairs[:,0],ids)].T
    # Leave sharp transitions at the lids, hem and bow alone.
    for _ in range(2):
        blend=np.clip(((n[a]*n[b]).sum(1)-.5)*3,0,1)
        accum=np.zeros_like(n)
        np.add.at(accum,a,n[b]*blend[:,None])
        n[ids]+=accum[ids]*.28
        n[ids]/=np.maximum(np.linalg.norm(n[ids],axis=1,keepdims=True),1e-10)
    return n
