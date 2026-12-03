"""Reproject the four near maps onto the same upright/half-turned islands at higher atlas coverage."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys
P=Path(__file__).resolve().parents[1]

from glb import Glb,png
from texlib import raster,corresponding_uv,bilinear,nearest,pad

before=np.load(P/'work/layout.npz')['uv']
packed=np.load(P/'work/packed180.npz')['uv']
a=(before[:,1:]-before[:,:1]).reshape(len(before),4)
b=(packed[:,1:]-packed[:,:1]).reshape(len(before),4)
scale=np.vdot(abs(a),abs(b))/np.vdot(a,a)
direction=np.sign((a*b).sum(1));direction[direction==0]=1
assert np.max(abs(a*scale*direction[:,None]-b))<1e-5, 'unexpected rotation/shear'
assert scale*scale*.537 >= .55
source=Glb(P/'work/before_rework/mm6_bh.glb')
# Keep the entire old eye chart at its painted texel density, including the pupil edge.
# Translation in whole 1K texels also lands exactly on the 2K grid.
layout=np.load(P/'work/layout.npz')
labels=layout['island']
pr=source.doc['meshes'][0]['primitives'][0]
tri=source.accessor(pr['indices']).reshape(-1,3)
eye=(source.accessor(pr['attributes']['JOINTS_0'])[tri[:,0],0]==2)
eye_labels=np.unique(labels[:len(tri)][eye])
for label in eye_labels:
    mask=labels==label
    sign=direction[np.flatnonzero(mask)[0]]
    center=packed[mask].mean((0,1))
    shift=np.round((center-sign*before[mask].mean((0,1)))*1024)/1024
    packed[mask]=sign*before[mask]+shift
assert packed.min()>=0 and packed.max()<=1
import shapely
from shapely import STRtree
polys=shapely.polygons(packed)
x,y=STRtree(polys).query(polys,predicate='intersects')
assert not np.any(labels[x]!=labels[y]), 'eye chart interferes with another footprint'
print('locked ocular charts',len(eye_labels),'of',len(set(labels)))
images={}
for size in [1024,2048]:
    # LOD1 uses the same charts. Paint the union, with LOD0 owning shared surface samples.
    ids,bary=raster(packed,size)
    cov,uv=corresponding_uv(ids,bary,before)
    for i in range(4):
        im=source.image(i)
        if im.width!=size: continue
        data=np.asarray(im).astype(np.float32)
        samples=(nearest if i==2 else bilinear)(data,uv)
        if i==0:
            reverse=direction[ids[cov]]<0
            samples[reverse,:2]=255-samples[reverse,:2]
        out=np.zeros_like(data,dtype=np.uint8)
        out[cov]=samples.round().clip(0,255).astype(np.uint8)
        images[i]=png(Image.fromarray(pad(out,cov)))
g=source
at=0
for m in g.doc['meshes'][:2]:
    prim=m['primitives'][0]
    tri=g.accessor(prim['indices']).reshape(-1,3)
    idx=prim['attributes']['TEXCOORD_0']
    uv=g.accessor(idx)
    updated=packed[at:at+len(tri)]
    assert np.allclose(uv[tri],before[at:at+len(tri)])
    uv[tri]=updated
    assert np.max(abs(uv[tri]-updated))<1e-6
    g.set_accessor(idx,uv);at+=len(tri)
for i,payload in images.items(): g.set_image(i,payload)
g.save(P/'work/repacked.glb')
print('Uniform nonocular near-chart scale',scale)
