"""Bound the folds of a fixed triangulation, with a quadratic rest-position penalty."""
import numpy as np
from collections import defaultdict

def pairs(v,t,labels,sharp):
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
            if k in sharp:continue
            if mat==labels[i]:
                groups[mat].append((i,j))
            elif 'Hair' in (mat,labels[i]):
                groups['Hairline'].append((i,j))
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
    return result

if __name__=='__main__':
    from scipy.optimize import minimize
    from scipy.spatial import cKDTree
    import sys
    d=np.load(sys.argv[1])
    v,t,tags,free=[d[k] for k in ('v','tri','tags','free')]
    groups=pairs(v,t,tags,set(map(tuple,d['sharp'])))
    i,j=np.array([p for g in groups.values() for p in g]).T
    near=np.unique(t[np.array(groups.get('Hairline',[]),int).ravel()])
    roots=np.isin(t,near).any(1)
    target=np.full(len(i),33.4)
    target[roots[i]&roots[j]]=30. if d['polish'] else 23.
    if d['polish']:target[(tags[i]=='Neck')&(tags[j]=='Neck')]=30.
    cosine=np.cos(np.radians(target))
    mirror=np.array([-1.,1.,1.])
    dist,other=cKDTree(v).query(v*mirror)
    other[dist>.01]=-1
    sym=np.flatnonzero(other>=0)
    def symmetric(delta):
        delta[sym]=.5*(delta[sym]+delta[other[sym]]*mirror)
        return delta
    # Scale the fit by local edge lengths to keep the steps balanced.
    unit=np.full(len(v),20.)
    for a,b in zip(t.T,np.roll(t,1,1).T):
        np.minimum.at(unit,a,np.linalg.norm(v[a]-v[b],axis=1))
    scale_x=np.repeat(unit[free].clip(.25,15)/10,3)
    a0,b0=t[:,:2].T
    minimum=np.minimum(np.linalg.norm(v[a0]-v[b0],axis=1)*.52,6)
    a,b,c=v[t].transpose(1,0,2)
    area_min=np.minimum(45.,.4*np.linalg.norm(np.cross(b-a,c-a),axis=1))
    # Keep the posterior neck full and the free sweep seated, even where the tangent reverses.
    seat=np.array([],int)
    target_y=np.array([])
    if d['fit'] and 'Hair' in tags:
        locks=d['fall']
        nape=d['neck'][1:4,9:16].ravel()
        x,y,z=v[locks].T
        near=(abs(x)<26)&(1463<z)&(z<1499)&(y<80)
        seat=np.r_[nape,locks[near]]
        target_y=np.r_[np.interp(v[nape,2],[1430,1460,1480],[21,26,23])-.008*v[nape,0]**2,28-.003*v[locks[near],0]**2]
    edge=d['selvage'] if 'Cloak' in tags else np.empty((0,2),int)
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
        error=np.maximum(0,cosine-(n[i]*n[j]).sum(1))
        ni,nj=error[:,None]*n[j],error[:,None]*n[i]
        g=np.zeros_like(n)
        np.add.at(g,i,-ni)
        np.add.at(g,j,-nj)
        g=(g-n*(n*g).sum(1,keepdims=True))/scale
        thin=np.minimum(scale[:,0]-area_min,0)
        g+=n*(.00035*thin)[:,None]
        gb,gc=np.cross(ac,g),np.cross(g,ab)
        grad=np.zeros_like(v)
        for k,r in enumerate((-gb-gc,gb,gc)): np.add.at(grad,t[:,k],r)
        diff=q[a0]-q[b0]
        length=np.linalg.norm(diff,axis=1)
        short=np.minimum(length-minimum,0)
        stretch=diff*(.015*short/length)[:,None]
        np.add.at(grad,a0,stretch)
        np.add.at(grad,b0,-stretch)
        span=q[edge[:,0]]-q[edge[:,1]]
        norm=np.linalg.norm(span,axis=1)
        err=norm-np.clip(norm,10.5,12.7)
        force=span*(.005*err/norm)[:,None]
        np.add.at(grad,edge[:,0],force)
        np.add.at(grad,edge[:,1],-force)
        offset=q[seat,1]-target_y
        grad[seat,1]+=1e-4*offset
        return .5*(.005*(err@err)+1e-4*(offset@offset)+error@error+.00035*(thin@thin)+.015*(short@short)+penalty*(x@x)),(symmetric(grad)[free].ravel()+penalty*x)*scale_x
    x=np.zeros(len(free)*3)
    for penalty in [3e-5,1e-6,1e-8]:
        if penalty<1e-6:seat=np.array([],int);target_y=np.array([])
        x=minimize(objective,x,jac=True,method='L-BFGS-B',options=dict(maxiter=120,ftol=1e-12)).x
    delta=np.zeros_like(v)
    delta[free]=(x*scale_x).reshape(-1,3)
    np.save(sys.argv[2],v+symmetric(delta))
