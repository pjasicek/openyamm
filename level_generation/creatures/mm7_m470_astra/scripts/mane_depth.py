"""Depth (mm) of the hair in the back: a hair point counts when it lies outside the skin at rest. The back itself is searched for the nearest face, so the number is a true depth."""
from check import *
back=F[(select('Chest','Suit'))[F].all(1)]; ix=np.flatnonzero(mane); t,w=g.world('Standing'); d0,_=fast.nearest(skin(w,0)[ix],skin(w,0),back,.15); free=ix[(d0>0)&(V[ix,1]<1.5)]
print('hair points outside the skin at rest',len(free),'of',len(ix))
for role in ('Standing','Walking','Running','Sprint','Hit','Attack','Fidget'):
    t,w=g.world(role); out=[]
    for look in [(0,0),(35,15),(35,-15),(-35,15),(-35,-15)]:
        q=[]
        for i in range(0,len(t),1 if len(t)<50 else 3):
            x=skin(w,i,*look); d,_=fast.nearest(x[free],x,back,.06); k=d.argmin(); q.append((round(float(-d[k]*1000),1),i,int((d<-.004).sum()),*(int(v) for v in V[free[k]]*1000)))
        out.append(max(q))
    print(role,'straight',out[0],'looks',max(out[1:]))
import sys
if len(sys.argv)>1:
    t,w=g.world(sys.argv[1]); x=skin(w,int(sys.argv[2])); d,h=fast.nearest(x[free],x,back,.06); o=np.argsort(d)[:8]
    for k in o: print(round(float(d[k]*1000),1),(V[free[k]]*1000).round(),x[free[k]].round(3),'face',x[back[h[k]]].mean(0).round(3),part[back[h[k]][0]])
