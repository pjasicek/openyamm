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
            elif {mat,labels[i]} & {'Hair','Beard'}:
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
    near=np.unique(t[np.array(groups['Hairline'],int).ravel()])
    roots=np.isin(t,near).any(1)
    target=np.full(len(i),33.9)
    target[roots[i]&roots[j]]=31.8
    cosine=np.cos(np.radians(target))
    mirror=np.array([-1.,1.,1.])
    dist,other=cKDTree(v).query(v*mirror)
    other[dist>.01]=-1
    sym=np.flatnonzero(other>=0)
    def symmetric(delta):
        delta[sym]=.5*(delta[sym]+delta[other[sym]]*mirror)
        return delta
    import json
    from pathlib import Path
    fall=json.loads(Path(sys.argv[1]).with_name('locks.json').read_text())
    lines=fall['rails']
    outer,inner=np.array([(a,b) for rim in fall['ends'] for a,b in zip(rim[:len(rim)//2],rim[::-1])]).T
    # Let the short rounded ends turn back to the cloth.
    arcs=[line[:-3] for line in lines]
    lead,mid,tail=np.array([p for g in arcs for p in zip(g,g[1:],g[2:])]).T
    # Restrict the optimization to outlying bends and their neighbours.
    n=normals(v,t)
    bad=(n[i]*n[j]).sum(1)<cosine
    if not bad.any():
        np.save(sys.argv[2],v)
        sys.exit()
    keep=np.unique(t[np.r_[i[bad],j[bad]]])
    keep=np.unique(np.r_[keep,lead,mid,tail])
    free=np.unique(t[np.isin(t,keep).any(1)])
    faces=np.isin(t,free).any(1)
    pairs=faces[i]|faces[j]
    i,j,cosine=i[pairs],j[pairs],cosine[pairs]
    faces[i]=faces[j]=True
    lookup=faces.cumsum()-1
    i,j,t=lookup[i],lookup[j],t[faces]
    # Scale the fit by local edge lengths to keep the steps balanced.
    unit=np.full(len(v),20.)
    for a,b in zip(t.T,np.roll(t,1,1).T):
        np.minimum.at(unit,a,np.linalg.norm(v[a]-v[b],axis=1))
    scale_x=np.repeat(unit[free].clip(.25,15)/10,3)
    a0,b0=t[:,:2].T
    minimum=np.minimum(np.linalg.norm(v[a0]-v[b0],axis=1)*.52,6)
    a,b,c=v[t].transpose(1,0,2)
    # Keep useful cloth length at the three rows in the armpit.
    sections=json.loads(Path(sys.argv[1]).with_name('sections.json').read_text())
    rows=np.array(sections['sleeve'][:4])
    shift=(len(v)-sections['arms'])//2
    under=rows[:3,6:11].ravel()
    seam=set(np.r_[under,under+shift])
    minimum[np.array([a in seam and b==a+16 or b in seam and a==b+16 for a,b in zip(a0,b0)])]=14.5
    area_min=np.minimum(45.,.4*np.linalg.norm(np.cross(b-a,c-a),axis=1))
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
        # Maintain the thickness of the hair even where the very last quad turns in.
        diff=q[outer]-q[inner]
        length=np.linalg.norm(diff,axis=1)
        error_rim=length-np.clip(length,3.4,4.6)
        g=(.05*error_rim/length)[:,None]*diff
        grad[outer]+=g
        grad[inner]-=g
        ab,bc=q[mid]-q[lead],q[tail]-q[mid]
        l,r=np.linalg.norm(ab,axis=1),np.linalg.norm(bc,axis=1)
        u,w=ab/l[:,None],bc/r[:,None]
        dot=(u*w).sum(1)
        turn=np.maximum(0,np.cos(np.radians(11.45))-dot)
        left=4*(turn/l)[:,None]*(w-u*dot[:,None])
        right=4*(turn/r)[:,None]*(u-w*dot[:,None])
        np.add.at(grad,lead,left)
        np.add.at(grad,mid,right-left)
        np.add.at(grad,tail,-right)
        return .5*(4*(turn@turn)+.05*(error_rim@error_rim)+error@error+.00035*(thin@thin)+.015*(short@short)+penalty*(x@x)),(symmetric(grad)[free].ravel()+penalty*x)*scale_x
    x=np.zeros(len(free)*3)
    for penalty in [3e-5,1e-6,1e-8]:
        x=minimize(objective,x,jac=True,method='L-BFGS-B',options=dict(maxiter=170,ftol=1e-12)).x
    delta=np.zeros_like(v)
    delta[free]=(x*scale_x).reshape(-1,3)
    np.save(sys.argv[2],v+symmetric(delta))
