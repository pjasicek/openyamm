"""Fit far shading normals to the outward near surface inside each anatomical shell."""
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
from detached_parts_audit import closest_on_triangles

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)

def fit(tri,groups,src,srctri,source_groups):
    flat=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    source=src['POSITION'][srctri];centres=source.mean(1)
    original=unit(np.cross(source[:,1]-source[:,0],source[:,2]-source[:,0]))
    # Sample inside each coarse face. Coincident near seam vertices can carry the reverse side's normal.
    bary=np.array([[.76,.12,.12],[.12,.76,.12],[.12,.12,.76],[1/3]*3])
    samples=np.einsum('bk,tkj->tbj',bary,tri);reference=np.zeros_like(samples)
    for group in np.unique(groups):
        sf=np.flatnonzero(source_groups==group);dst=np.flatnonzero(groups==group)
        p=samples[dst].reshape(-1,3);n=np.repeat(flat[dst],4,axis=0);k=min(64,len(sf))
        hits=sf[cKDTree(centres[sf]).query(p,k=k)[1].reshape(-1,k)]
        tris=source[hits].reshape(-1,3,3)
        q,bc=closest_on_triangles(np.repeat(p,k,axis=0),*tris.transpose(1,0,2))
        cost=np.linalg.norm(q.reshape(-1,k,3)-p[:,None],axis=-1)
        cost+=.055*np.maximum(0,.85-(original[hits]*n[:,None]).sum(2))
        pick=cost.argmin(1);idx=np.arange(len(p));sfidx=hits[idx,pick]
        weights=bc.reshape(-1,k,3)[idx,pick]
        normals=unit(np.einsum('nk,nkj->nj',weights,src['NORMAL'][srctri[sfidx]]))
        reference[dst]=normals.reshape(-1,4,3)
    corners=unit(.72*reference[:,:3]+.28*reference[:,3,None])
    # Smooth along a shared geometric vertex while keeping the two faces of a thin beard separate.
    edges=defaultdict(list)
    for i,face in enumerate(tri.round(6)):
        for j,point in enumerate(face):edges[tuple(point)].append((i,j))
    out=corners.copy()
    for incident in edges.values():
        idx,j=np.asarray(incident).T
        for fi,ci in incident:
            same=(flat[idx]@flat[fi]>.45)&(groups[idx]==groups[fi])
            out[fi,ci]=unit(corners[idx[same],j[same]].sum(0)) if same.any() else corners[fi,ci]
    return out.astype('f')
