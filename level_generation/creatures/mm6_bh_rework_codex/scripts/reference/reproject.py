"""Reproject the four near maps onto the same upright/half-turned islands at higher atlas coverage."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'mm8_m560_texpass_claude/scripts'))
from glb import Glb,png
from texlib import raster,corresponding_uv,bilinear,nearest,pad

before=np.load(P/'work/layout.npz')['uv']
packed=np.load(P/'work/packed180.npz')['uv']
a=(before[:,1:]-before[:,:1]).reshape(len(before),4)
b=(packed[:,1:]-packed[:,:1]).reshape(len(before),4)
scale=np.vdot(abs(a),abs(b))/np.vdot(a,a)
direction=np.sign((a*b).sum(1));direction[direction==0]=1
assert np.max(abs(a*scale*direction[:,None]-b))<1e-5, 'unexpected rotation/shear'
assert scale*scale*.520 >= .55
source=Glb(P/'work/before_rework/mm7_m434.glb')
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
for stem in ('mm7_m434','mm8_m560'):
    g=Glb(P/f'work/{stem}_rig.glb')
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
    g.save(P/f'export/{stem}.glb')
print('Uniform near-chart scale',scale)

