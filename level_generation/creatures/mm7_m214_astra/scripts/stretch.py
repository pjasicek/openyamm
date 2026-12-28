"""Longest deformed edge by material on the exported body, rest and peak in mm."""
from film import *
for clip in ['Attack','Death','Fidget']:
    v,j=frames(clip)
    parts=g['parts'][g['part']]
    for name in g['mats']:
        if name in ('String','nock','copper','shaft','fletch'): continue
        t=T[g['mats'][g['mat']]==name]
        a,b=t[:,[0,1,1,2,2,0]].reshape(-1,2).T
        l=np.linalg.norm(V[a]-V[b],axis=1)
        keep=(l>.002)
        if not keep.any(): continue
        a,b,l=a[keep],b[keep],l[keep]
        q=np.linalg.norm(v[:,a]-v[:,b],axis=-1)/l
        i,k=np.unravel_index(q.argmax(),q.shape)
        print(clip,name,i,round(q.max(),2),np.round(1000*V[[a[k],b[k]]],1).ravel(),round(1000*l[k],2),round(q[i,k]*1000*l[k],2))
