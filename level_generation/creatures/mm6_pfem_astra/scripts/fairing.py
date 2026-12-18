"""Bound the folds of a fixed triangulation, with a quadratic rest-position penalty."""
import numpy as np
from collections import defaultdict

def pairs(v,t,labels,tips):
    edge={}
    groups=defaultdict(list)
    for j,(a,b,c) in enumerate(t):
        mat=labels[j]
        for x,y in [(a,b),(b,c),(c,a)]:
            k=tuple(sorted((x,y)))
            if k not in edge:
                edge[k]=j
                continue
            i=edge.pop(k)
            if mat!=labels[i] or mat not in ('Hair','Braid','Band'): continue
            group=mat
            if mat=='Hair' and max(abs(v[x,0]),abs(v[y,0]))<.01 and min(v[x,2],v[y,2])>1580: group='part'
            if x in tips and y in tips: group='end'
            groups[group].append((i,j))
    return groups

def normals(v,t):
    a,b,c=v[t].transpose(1,0,2)
    raw=np.cross(b-a,c-a)
    return raw/np.linalg.norm(raw,axis=1,keepdims=True)

def angles(v,t,groups):
    n=normals(v,t)
    result={}
    for k,index in groups.items():
        i,j=np.array(index).T
        a=np.degrees(np.arccos(np.clip((n[i]*n[j]).sum(1),-1,1)))
        result[k]=dict(edges=len(a),maximum_deg=round(float(a.max()),4),over_35=int((a>35).sum()))
        if a.max()>35 and k not in ('part','end'):
            print(k,np.round(v[t[[i[a.argmax()],j[a.argmax()]]]],1).tolist())
    return result

if __name__=='__main__':
    from scipy.optimize import minimize
    from scipy.spatial import cKDTree
    import sys
    d=np.load(sys.argv[1])
    v,t,tags,free,tips=[d[k] for k in ('v','tri','tags','free','tips')]
    groups=pairs(v,t,tags,set(tips))
    i,j=np.array([p for k,pairs_ in groups.items() if k not in ('part','end') for p in pairs_]).T
    # Keep bilateral symmetry on the crown, leaving the plait asymmetric.
    mirror=np.array([-1.,1.,1.])
    dist,other=cKDTree(v).query(v*mirror)
    other[(dist>.001)|(v[:,2]<1420)]=-1
    sym=np.flatnonzero(other>=0)
    def symmetric(delta):
        delta[sym]=.5*(delta[sym]+delta[other[sym]]*mirror)
        return delta
    # Scale the fit by local edge lengths to keep the steps balanced.
    unit=np.full(len(v),20.)
    for a,b in zip(t.T,np.roll(t,1,1).T):
        np.minimum.at(unit,a,np.linalg.norm(v[a]-v[b],axis=1))
    scale_x=np.repeat(unit[free].clip(.25,15)/10,3)
    def objective(x):
        x=x*scale_x
        delta=np.zeros_like(v)
        delta[free]=x.reshape(-1,3)
        q=v+symmetric(delta)
        a,b,c=q[t].transpose(1,0,2)
        ab,ac=b-a,c-a
        raw=np.cross(ab,ac)
        scale=np.linalg.norm(raw,axis=1,keepdims=True)
        n=raw/scale
        error=np.maximum(0,np.cos(np.radians(33.7))-(n[i]*n[j]).sum(1))
        ni,nj=error[:,None]*n[j],error[:,None]*n[i]
        g=np.zeros_like(n)
        np.add.at(g,i,-ni)
        np.add.at(g,j,-nj)
        g=(g-n*(n*g).sum(1,keepdims=True))/scale
        gb,gc=np.cross(ac,g),np.cross(g,ab)
        grad=np.zeros_like(v)
        for k,r in enumerate((-gb-gc,gb,gc)): np.add.at(grad,t[:,k],r)
        return .5*(error@error+penalty*(x@x)),(symmetric(grad)[free].ravel()+penalty*x)*scale_x
    x=np.zeros(len(free)*3)
    for penalty in [1e-4,2e-6]:
        x=minimize(objective,x,jac=True,method='L-BFGS-B',options=dict(maxiter=420,ftol=1e-12)).x
    delta=np.zeros_like(v)
    delta[free]=(x*scale_x).reshape(-1,3)
    np.save(sys.argv[2],v+symmetric(delta))
