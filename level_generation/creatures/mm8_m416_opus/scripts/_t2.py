from geo import *
from glb import *
g=Glb(A_/'mm8_m416_crossbow.glb'); v,f,u,_,_=g.mesh(); v=v@UP.T
w,inv=np.unique(np.round(v,5),axis=0,return_inverse=True); inv=inv.ravel(); e=edges([list(inv[x]) for x in f])
import scipy.sparse as sp; n,l=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)),e.T),(len(w),)*2))
for i in range(n):
    q=w[l==i]
    if len(q)>5: print(i,len(q),q.min(0).round(3),q.max(0).round(3),(l[inv[f[:,0]]]==i).sum())
i=[i for i in range(n) if abs(w[l==i][:,2].mean()+.01)<.03 and np.ptp(w[l==i][:,1])>.06 and np.ptp(w[l==i][:,2])<.09][:1]
if i:
    q=w[l==i[0]]; c=q.mean(0); _,s,vt=np.linalg.svd(q-c); print('handle',c.round(4),vt[0].round(3),((q-c)@vt[0]).min().round(3),((q-c)@vt[0]).max().round(3), np.linalg.norm((q-c)-np.outer((q-c)@vt[0],vt[0]),axis=1).max().round(4))
for z in np.arange(-.23,.36,.03):
    s=v[np.abs(v[:,2]-z)<.018]; s=s[np.abs(s[:,0])<.03]
    if len(s): print(round(z,2),s.min(0).round(3)[:2],s.max(0).round(3)[:2],len(s))
for a in ('bolt','string_l','string_r'):
    g=Glb(A_/f'mm8_m416_{a}.glb'); v=g.mesh()[0]@UP.T; print(a,v.min(0).round(3),v.max(0).round(3))
b=Glb(A_/'mm8_m416.glb'); _,t,q,s=b.clip('Standing',times=[0.]); W=b.world(t,q,s)[0]
Mc=W[b.ix['Crossbow']]
for n in ('Bolt','Socket_Bolt','StringL','StringR'):
    M=np.linalg.inv(Mc)@W[b.ix[n]]; print(n,(UP@M[:3,3]).round(4),(UP@M[:3,:3]@UP.T).round(3).tolist())
