"""twins.py: which faces of the new parts and of the robe beside the V can be seen from their back; wexport.py gives those a reversed twin with the same UVs, because the game draws front faces only."""
import numpy as np
from bvh import Tree
from parts import W,vdist,unit
NEW=('Chest','ChestC','CollarA','CollarB','StandB','CollarC')
rng=np.random.default_rng(3);DIR=unit(rng.normal(size=(90,3)));DIR=DIR[abs(DIR[:,2])<.9]
def seen(v,f,m,mp,wear):
    """bool per face"""
    v=v.astype(float);m=m.astype(str);gone=(mp.astype(str)=='vee')&(vdist(v[f].mean(1))>0);p=v[f];fn=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]));c=p.mean(1);near=(m=='Wrap')&(vdist(c)>-.10)&(c[:,2]>1.05);out=np.zeros(len(f),bool)
    for t in 'abc':
        on=np.array([t in x for x in wear])&~gone;ids=np.flatnonzero(on);T=Tree(v,f[on]);cand=np.flatnonzero(on&(np.isin(m,NEW)|near))
        hit=np.zeros(len(cand));tot=np.zeros(len(cand))
        for w in ((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
            q=(p[cand]*np.array(w)[None,:,None]).sum(1)-fn[cand]*.0015
            for d in DIR:
                k=fn[cand]@d<-.15
                if not k.any():continue
                j=T.ray(q[k],np.broadcast_to(d,(int(k.sum()),3)).copy(),3.)[1];tot[k]+=1;hit[np.flatnonzero(k)]+=j<0
        out[cand]|=hit/np.maximum(tot,1)>.03
    return out
