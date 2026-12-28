"""Fast back-face diagnosis on the reduced bind data before checking the GLB with Blender."""
from actor import *
from coverage import raster
from collections import Counter
import math
for level in (3,2,1):
    a=np.load(P/f'work/rig_LOD{level}.npz')
    f=a['f']
    tags2=a['mats'][a['mat']]
    rest=np.c_[a['v']@C,np.ones(len(a['v']))]
    bounds=Counter()
    for c in body.clips:
        t,w=g.world(c)
        b=np.stack([w[n] for n in names],axis=1)@body.ib
        for frac in ((.25,.75) if c in ['Standing','Walking','Jog'] else [0,.2,.35,.5,.65,.8,1]):
            k=np.searchsorted(t,t[-1]*frac-1e-4)
            v=np.einsum('ij,jab,ib->ia',a['w'],b[k,:,:3],rest,optimize=True)
            for az,el in [(r,e) for r in range(0,360,60) for e in (-25,15)]+[(0,-60),(0,60)]:
                z,e=np.radians([az,el])
                d=-np.array([np.sin(z)*np.cos(e),np.sin(e),np.cos(z)*np.cos(e)])
                u=np.cross(d,[0,1,0])
                u/=np.linalg.norm(u)
                q=v@np.stack([u,np.cross(u,d),d],axis=1)
                q[:,:2]=(q[:,:2]-q[:,:2].min(0))/.014+.5
                tri=q[f]
                front=raster(tri,192,True,True)
                y,x,ii,wc=raster(tri,192)
                back=np.sum(tri[ii,:,2]*wc,axis=1)
                bad=ii[back<front[y,x]-.025]
                if len(bad):bounds.update((str(tags2[x]),int(x),c) for x in bad)
    print(level,sum(bounds.values()),bounds.most_common(24),flush=True)
