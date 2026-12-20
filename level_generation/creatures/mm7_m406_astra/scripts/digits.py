"""Measure both hands on the evaluated trial. Compare finger centrelines with the guard reference."""
from fit import *

def gap(a,b):
    # Minimum distance over all edge pairs plus vertex projections inside opposite faces.
    d=np.inf
    for A,D in ((a,b),(b,a)):
        n=np.cross(D[:,1]-D[:,0],D[:,2]-D[:,0])
        n/=np.linalg.norm(n,axis=1)[:,None]
        side=np.cross(n[:,None],np.roll(D,-1,1)-D)
        pts=np.unique(A.reshape(-1,3),axis=0)
        delta=pts[:,None,None]-D
        inside=(np.einsum('ijkl,jkl->ijk',delta,side)>=0).all(2)
        d=min(d,np.min(abs(np.einsum('ijk,jk->ij',delta[:,:,0],n))[inside],initial=np.inf))
    def edges(x):
        return np.unique(np.stack((x,np.roll(x,-1,1)),2).reshape(-1,2,3),axis=0)
    A,D=edges(a),edges(b)
    r=A[:,None,0]-D[None,:,0]
    u,v=A[:,None,1]-A[:,None,0],D[None,:,0]-D[None,:,1]
    def dot(a,b):return np.sum(a*b,axis=-1)
    aa,bb,ab=dot(u,u),dot(v,v),dot(u,v)
    ar,br=dot(u,r),dot(v,r)
    t=np.clip((br*ab-ar*bb)/np.maximum(aa*bb-ab*ab,1e-12),0,1)
    h=np.clip(-(br+t*ab)/bb,0,1)
    t=np.clip(-(ar+h*ab)/aa,0,1)
    return min(d,np.linalg.norm(r+u*t[:,:,None]+v*h[:,:,None],axis=-1).min())

def measure(q):
    groups=[tri[np.isin(tri,path[1:]).all(1)] for path in paths]
    gaps=[gap(q[a],q[b]) for a,b in zip(groups,groups[1:])]
    lengths=np.linalg.norm(np.diff(local[paths].mean(2),axis=1),axis=2).sum(1)
    ratios=lengths/lengths[2]
    dist=clearance(q-origin,tri)
    contact=[dist[np.isin(tri,path[1:]).any(1)].min() for path in paths[1:]]
    return dict(lengths_mm=lengths.tolist(),ratios=ratios.tolist(),adjacent_gaps_mm=gaps,
                fingers_to_grip_mm=contact,minimum_to_grip_mm=dist.min())
if __name__=='__main__':print(measure(close()[0]))
