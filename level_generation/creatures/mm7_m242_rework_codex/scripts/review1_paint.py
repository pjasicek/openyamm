"""Reproject a reduced triangle into one painted island of the installed distant atlas."""
from common import np
from scipy.spatial import cKDTree

def reproject(src,tri,dst,faces):
    v=src['POSITION'][tri].astype(float);p=dst['POSITION'][faces].astype(float)
    def normals(q):
        n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-14)
    centers=p.mean(1);normal=normals(p)
    # Use location and outward direction so the skull, dark cowl lining and overlapping strips keep their own paint.
    _,candidates=cKDTree(np.c_[centers,.06*normal]).query(np.c_[v.mean(1),.06*normals(v)],k=12)
    def bary(t,q):
        a,b=t[...,1,:]-t[...,0,:],t[...,2,:]-t[...,0,:]
        d=q-t[...,0,:]
        dot=lambda x,y:(x*y).sum(-1)
        aa,ab,bb,ad,bd=dot(a,a),dot(a,b),dot(b,b),dot(a,d),dot(b,d)
        det=np.maximum(aa*bb-ab*ab,1e-20)
        u=(bb*ad-ab*bd)/det;w=(aa*bd-ab*ad)/det
        return np.stack((1-u-w,u,w),axis=-1)
    bc=bary(p[candidates],v.mean(1)[:,None,:])
    bc=np.maximum(bc,0);bc/=bc.sum(-1,keepdims=True)
    near=np.einsum('tki,tkij->tkj',bc,p[candidates])
    error=np.linalg.norm(near-v.mean(1)[:,None,:],axis=2)+.04*(1-(normal[candidates]*normals(v)[:,None]).sum(2))
    match=candidates[np.arange(len(v)),error.argmin(1)]
    weights=bary(p[match][:,None],v)
    weights=np.maximum(weights,0);weights/=weights.sum(-1,keepdims=True)
    return (weights@dst['TEXCOORD_0'][faces[match]]).reshape(-1,2)
