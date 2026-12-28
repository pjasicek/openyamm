from knuckles import surface
import numpy as np
from collections import Counter
v,f,w=surface([[i*4+j for j in range(4)] for i in range(5)],20,21,-1)
e=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
print(len(f),'triangles',len(v),'vertices')
assert len(np.unique(e,axis=0))==len(e) and set(map(tuple,e))==set(map(tuple,e[:,::-1]))
assert len(f)<750
p=np.array([0,.077,.048])
for a,b in e:
    r=(v[a]-p)[1:]
    h=(v[b]-v[a])[1:]
    d=np.linalg.norm(r+h*np.clip((-r@h)/max(1e-10,h@h),0,1))
    assert d>=.03195,(a,b,v[a],v[b],d)


import fast
def interior_cross(v,f):
    edges=fast.edges(f)
    pts=v[edges]
    pts=pts*.998+pts[:,::-1]*.002
    ind=np.arange(pts.size//3).reshape(-1,2)
    close=edges[fast.pierce(pts.reshape(-1,3),ind,v,f)]
    return [e.tolist() for e in close if fast.pierce(v,e[None,:],v,f[~((f==e[0])|(f==e[1])).any(axis=1)]).any()]
assert not interior_cross(v,f)
