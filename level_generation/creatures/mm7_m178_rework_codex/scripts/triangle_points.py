"""Closest points on paired triangles, including edges and collapsed triangles."""
import numpy as np
def closest(tri,points):
    a,b,c=tri.transpose(1,0,2);ab=b-a;ac=c-a;ap=points-a
    dot=lambda x,y:np.einsum('ij,ij->i',x,y)
    aa=dot(ab,ab);bb=dot(ac,ac);cross=dot(ab,ac);denom=aa*bb-cross*cross
    d=np.where(abs(denom)>1e-18,denom,1)
    v=(bb*dot(ap,ab)-cross*dot(ap,ac))/d;w=(aa*dot(ap,ac)-cross*dot(ap,ab))/d
    bary=np.column_stack([1-v-w,v,w])
    inside=(bary.min(1)>=0)&(abs(denom)>1e-18)
    best=np.where(inside,np.linalg.norm(np.einsum('ij,ijk->ik',bary,tri)-points,axis=1),np.inf)
    for i,j in ((0,1),(1,2),(2,0)):
        e=tri[:,j]-tri[:,i];u=np.clip(dot(points-tri[:,i],e)/np.maximum(dot(e,e),1e-16),0,1)
        dist=np.linalg.norm(points-tri[:,i]-u[:,None]*e,axis=1);take=dist<best
        bary[take]=0;bary[take,i]=1-u[take];bary[take,j]=u[take];best[take]=dist[take]
    return np.einsum('ij,ijk->ik',bary,tri),bary
