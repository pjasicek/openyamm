"""Additional culling check at actual keys. Project both sides and compare first depths."""
import pose as p
from fast import pf,pi,C,view_axes
import numpy as np
from collections import Counter
import sys
n=216
def hits(x,f,m,angles):
    center=(x.min(0)+x.max(0))*.5
    scale=(n-2)/2.62
    empty=np.zeros((len(f),9),'f4')
    rgb=np.zeros((n,n,3),'f4');ids=np.zeros((n,n),'i4')
    L=np.ones(9,'f4')
    hits=Counter()
    for r,u,d in angles:
        y=(x-center)@np.array([r,-u,-d]).T
        y[:,:2]=n/2+y[:,:2]*scale
        t=np.ascontiguousarray(y[f[:,[0,2,1]]],'f4')
        z=np.full((n,n),1e9,'f4');allz=z.copy()
        for cull,depth in [(1,z),(0,allz)]:
            C.raster(len(f),pf(t),pf(empty),pf(empty),n,n,pf(depth),pf(rgb),pi(ids),pf(L),cull)
        hits.update(m[ids[z-allz>.025]])
    return hits
angles=[view_axes(a,b) for a,b in ([(i,j) for i in range(0,360,60) for j in (15,-25)]+[(0,-60),(0,60)])]
def scan(level,quick):
    p.read(level)
    for c in p.clips:
        t,pose,q,w=p.motion(c)
        idx=range(len(t))
        if quick:idx=np.ceil(np.array([.25,.75] if c in ['Standing','Walking','Jog','Sprint','Running'] else [0,.2,.35,.5,.65,.8,1])*(len(t)-1)).astype(int)
        h=Counter();keys=[]
        for i in idx:
            a=hits(pose(i)[:p.gear],p.faces[p.faces[:,0]<p.gear],p.labels[p.faces[:,0]<p.gear],angles)
            if a:keys.append(int(i))
            h.update(a)
        print(level,c,len(idx),'keys',sum(h.values()),'samples >25mm',keys,{str(k):v for k,v in h.items()},flush=True)
if __name__=='__main__':
    for l in sys.argv[1:]:
        if l.isnumeric():scan(int(l),'quick' in sys.argv)
