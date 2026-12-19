"""Spend the boot studs' eighths on the shoulder roll, keeping the draped grid as cage."""
import numpy as np
def refine(v,t,g,coat,creases):
    studs=np.unique(t[g=='Stud']).reshape(-1,9)
    extra=studs[:,[2,6]].reshape(2,2,5)
    for ids in studs:
        for i in [2,6]:
            v[ids[i-1]]=(v[ids[i-1]]+v[ids[i]])*.5
            t[t==ids[i]]=ids[i-1]
    valid=np.diff(np.sort(t),axis=1).min(1)>0
    g,t=g[valid],t[valid]
    creases.difference_update([e for e in creases if any(u in extra for u in e)])
    rails=[]
    for side,col in enumerate([0,20]):
        rail=np.empty((2,11),int)
        rail[:,::2]=coat[:,1:7,col]
        rail[:,1::2]=extra[side]
        rails.append(rail)
        for layer in rail:
            for a,b,i in zip(layer[::2],layer[2::2],layer[1::2]):
                pair=np.where((t==a).any(1)&(t==b).any(1))[0]
                assert len(pair)==2
                orig=t[pair].copy()
                t[pair]=np.where(orig==a,i,orig)
                t=np.vstack([t,np.where(orig==b,i,orig)])
                g=np.r_[g,g[pair]]
                creases.update([tuple(sorted((a,i))),tuple(sorted((b,i)))])
        # Each split free edge has two diagonal faces. Join the new points across the edge.
        for j in range(1,11,2):
            a,b=rail[:,j]
            corners=rail[:,[j-1,j+1]].ravel()
            ids=np.flatnonzero(np.isin(t,np.r_[a,b,corners]).all(1)&(g=='Rim'))
            assert len(ids)==4
            # Reuse the boundary orientation from the first little triangle.
            q=t[ids]
            u,l=rail[:,j-1]
            r,d=rail[:,j+1]
            flip=any((list(h)+list(h))[k:k+2]==[a,u] for h in q for k in range(3))
            new=np.array([[u,a,l],[a,b,l],[a,r,b],[r,d,b]])
            t[ids]=new[:,::-1] if flip else new
        for layer in rail:
            p=v[layer[::2]].copy()
            v[layer[1::2]]=(p[:-1]+p[1:])*.5
            v[layer[-2]]=p[-2]*.86+p[-1]*.14
            for _ in range(3):
                q=v[layer]
                v[layer[1:-2]]=.25*q[:-3]+.50*q[1:-2]+.25*q[2:-1]
    return t,g,np.array(rails)
