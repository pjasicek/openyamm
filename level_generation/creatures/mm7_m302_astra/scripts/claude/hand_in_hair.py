"""hand_in_hair.py: how deep the left hand goes into the beard in Fidget, by winding number (check.py takes the nearest sampled surface and errs on thin locks)"""
import sys
from ren import *
from scipy.spatial import cKDTree
f=Fig(P/'export/mm7_m302_c.glb')
def tri(names): return f.F[np.isin(f.parts[f.F[:,0]],names)]
Fb=tri(['beard']); hand=np.flatnonzero(f.parts=='Lpalm'); allh=tri(['beard','lock','tache'])
def solid(x,V,T):                      # generalised winding number: 1 inside a closed shell, stable where parity is not
    a,b,c=[V[T[:,i]][None]-x[:,None] for i in range(3)]; A,B,C=[np.linalg.norm(q,axis=-1) for q in (a,b,c)]
    n=np.einsum('ijk,ijk->ij',a,np.cross(b,c)); d=A*B*C+(a*b).sum(-1)*C+(b*c).sum(-1)*A+(c*a).sum(-1)*B; return np.arctan2(n,d).sum(1)/(2*np.pi)
print('key: hand points inside the hair, deepest distance to the hair surface mm, inside the core only')
for k in range(4,72,2):
    X,_=f.pose(f.at('Fidget',k/30)); h=X[hand]; w=abs(solid(h,X,allh)); wc=abs(solid(h,X,Fb)); i=w>.5; j=wc>.5
    P_=X[allh].reshape(-1,3); r=np.random.default_rng(0).dirichlet((1,1,1),12); S=(X[allh][:,None]*r[None,:,:,None]).sum(2).reshape(-1,3); t=cKDTree(S); d=t.query(h)[0]*1000
    print(k,int(i.sum()),round(d[i].max(),1) if i.any() else 0,'core',int(j.sum()),round(d[j].max(),1) if j.any() else 0,' nearest',round(d.min(),1))
