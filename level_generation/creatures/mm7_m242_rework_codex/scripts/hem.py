"""Resolve contacts between free-ended native robe strips at their projected overlap vertices."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, eye, hstack, vstack
from collections import defaultdict
def polygon(subject,clip):
    # Clip two triangle footprints in (width,height) to compare their actual depths on the shared patch.
    cross=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
    poly=subject[:,:2]
    sign=np.sign(cross(clip[1,:2]-clip[0,:2],clip[2,:2]-clip[0,:2]))
    if sign==0:return []
    for i in range(3):
        a,b=clip[i,:2],clip[(i+1)%3,:2];h=sign*cross(b-a,poly-a)
        if h.min()>=0:continue
        if h.max()<=0:return []
        out=[]
        for j in range(len(poly)):
            k=j-1
            if (h[j]<0)!=(h[k]<0):out.append((poly[j]*h[k]-poly[k]*h[j])/(h[k]-h[j]))
            if h[j]>=0:out.append(poly[j])
        poly=np.array(out)
    return poly

def separate(pos, faces, labels):
    # A two-dimensional overlap of linear triangles needs a depth constraint only at its corners.
    xyz, inv = np.unique(pos.round(6), axis=0, return_inverse=True)
    mask=pos[faces,1].max(1)<1.07
    indices=inv[faces[mask]]
    pts=pos[faces[mask]].astype(float)
    groups=labels[faces[mask,0]]
    lo,hi=pts[:,:,:2].min(1),pts[:,:,:2].max(1)
    pairs=[]
    for i, t in enumerate(pts):
        possible=(hi[i]>=lo).all(1)&(hi>=lo[i]).all(1)&(groups!=groups[i])
        for j in np.flatnonzero(possible & (np.arange(len(groups))>i)):
            u=pts[j]; poly=polygon(t,u)
            if len(poly)<3:continue
            def bary(q):
                M=(q[1:,:2]-q[:1,:2]).T
                if abs(np.linalg.det(M))<1e-10:return
                b=np.linalg.solve(M,(np.array(poly)-q[0,:2]).T).T
                return np.c_[1-b.sum(1),b]
            a,b=bary(t),bary(u)
            if a is None or b is None:continue
            depth=a@t[:,2]-b@u[:,2]
            if depth.min()>.10 or depth.max()<-.10:continue
            pairs.append((i,j,a,b,depth))
    keys=sorted({k for i,j,*_ in pairs for k in [*indices[i],*indices[j]]})
    if not keys:return np.zeros(len(pos)),0.
    cols={k:i for i,k in enumerate(keys)}
    # Adjacent polygons on a pair of interleaving strips need a common over/under decision.
    align=defaultdict(list)
    for i,j,a,b,d in pairs:
        sign=1 if groups[i]<groups[j] else -1
        if d.min()<.020 and d.max()>-.020:
            align[tuple(sorted([groups[i],groups[j]]))].extend(d*sign)
    direction={k:(1 if -min(v)<=max(v) else -1) for k,v in align.items()}
    row=[];col=[];val=[];rhs=[]
    for i,j,a,b,d in pairs:
        group=tuple(sorted([groups[i],groups[j]]))
        sign=1 if d.min()>=.020 else -1 if d.max()<=-.020 else direction[group]*(1 if groups[i]<groups[j] else -1)
        joints=[cols[k] for k in [*indices[i],*indices[j]]]
        for c,h in zip(np.c_[a,-b],d):
            row.extend([len(rhs)]*6);col.extend(joints);val.extend(-sign*c);rhs.append(sign*h-.0015)
    n=len(keys);k=len(rhs)
    A=coo_matrix((val,(row,col)),shape=(k,n)).tocsr()
    # Penalize distortion along existing triangle edges and preserve shallow native folds.
    e=np.unique(np.sort(indices[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
    e=np.array([[cols[x],cols[y]] for x,y in e if x in cols and y in cols and x!=y])
    E=coo_matrix((np.tile([1.,-1.],len(e)),(np.repeat(np.arange(len(e)),2),e.ravel())),shape=(len(e),n)).tocsr()
    diff=vstack([eye(n),E]); m=diff.shape[0]
    D=vstack([hstack([A,coo_matrix((k,m)),-eye(k)]),
              hstack([diff,-eye(m),coo_matrix((m,k))]),hstack([-diff,-eye(m),coo_matrix((m,k))])])
    sol=linprog(np.r_[np.zeros(n),np.ones(n),np.full(len(e),1.2),np.full(k,2000.)],
                A_ub=D,b_ub=np.r_[rhs,np.zeros(2*m)],bounds=[(-.05,.05)]*n+[(0,None)]*(m+k),method='highs')
    assert sol.success
    shift=np.zeros(len(xyz));shift[keys]=sol.x[:n]
    return shift[inv],float(max(sol.x[-k:]))
if __name__=='__main__':
    from common import *
    from hands import components
    g=Glb(OLD)
    for mesh in g.json['meshes'][:4]:
        p=mesh['primitives'][0];v=g.accessor(p['attributes']['POSITION']);f=g.accessor(p['indices']).astype(int).reshape(-1,3)
        delta,err=separate(v,f,components(v,f))
        print(mesh['name'],np.max(abs(delta)),np.count_nonzero(delta),err,flush=True)
