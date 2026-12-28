"""density.py: texels per metre of each part on the finished atlases (2048 body, 1024 head and club), by area, without the never-seen faces; share of the atlas used"""
import numpy as np, sys
from pathlib import Path
P=Path(__file__).resolve().parents[3]; W=P/'work/tex'; names=[str(x) for x in np.load(W/'frozen/rig.npz')['parts']]
for s,N in (('Body',2048),('Head',1024),('Club',1024)):
    f=W/f'frozen/geo_{s}.npz'; q=np.load(f if f.exists() else W/f'geo_{s}.npz'); t=q['v'][q['f']]; u=q['uv']; a3=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2; a2=abs(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]))/2; d=np.sqrt(a2/np.maximum(a3,1e-12))*N; k=~q['lin']
    def med(m): o=np.argsort(d[m]); c=np.cumsum(a3[m][o]); return d[m][o][np.searchsorted(c,c[-1]/2)] if m.any() else 0
    print(s,'used',a2.sum().round(3),'median seen',round(med(k)),'all',round(med(np.ones(len(k),bool))),'seen area',a3[k].sum().round(2),{names[i]:round(med(k&(q['part']==i))) for i in np.unique(q['part'])})
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components      # islands of the seen surface: share on scraps under 8 faces
    c=np.unique(np.round(u.reshape(-1,2),6),axis=0,return_inverse=True)[1].reshape(-1,3); n=len(c); m=coo_matrix((np.ones(3*n),(np.repeat(np.arange(n),3),c.ravel())),shape=(n,c.max()+1)); l=connected_components(m@m.T,directed=False)[1]; z=np.bincount(l)[l]; print('   islands',l.max()+1,'seen surface on scraps',round(float(a3[k&(z<8)].sum()/a3[k].sum()),4))
