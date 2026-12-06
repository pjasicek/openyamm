"""Transfer the accepted painted surface through sewn and repacked rigid charts, including the LOD1 footprints."""
from pathlib import Path
import json
import numpy as np
from glb import Glb,png
from texlib import raster,corresponding_uv,bilinear,nearest,pad
P=Path(__file__).resolve().parents[1]
old=np.load(P/'work/layout.npz')['original']
new=np.load(P/'work/packed.npz')['uv'].astype('f4')
g=Glb(P/'work/rig.glb')
# For a similarity map, rotating the tangent XY coefficients by the UV chart angle preserves its world normals.
a=(old[:,1:]-old[:,:1]).astype(float);b=new[:,1:]-new[:,:1]
z=a[...,0]+1j*a[...,1];w=b[...,0]+1j*b[...,1]
k=(w*z.conj()).sum(1)/np.maximum((abs(z)**2).sum(1),1e-20)
assert np.max(abs(k[:,None]*z-w))<2e-6
for size in [1024,2048]:
    ids,bc=raster(new,size)
    cov,uv=corresponding_uv(ids,bc,old)
    for i in range(4):
        im=g.image(i)
        if im.width!=size:continue
        samples=(nearest if i==3 else bilinear)(np.asarray(im).astype('f4'),uv)
        if i==0:
            kk=k[ids[cov]];angle=kk/np.maximum(abs(kk),1e-15)
            vec=((samples[:,0]-127.5)+1j*(samples[:,1]-127.5))*angle
            samples[:,0]=127.5+vec.real;samples[:,1]=127.5+vec.imag
        out=np.zeros((size,size,samples.shape[1]),dtype='u1')
        out[cov]=samples.round().clip(0,255);g.set_image(i,png(pad(out,cov)))
at=0
for m in g.doc['meshes'][:2]:
    pr=m['primitives'][0];tri=g.accessor(pr['indices']).reshape(-1,3)
    idx=pr['attributes']['TEXCOORD_0'];uv=g.accessor(idx);chunk=new[at:at+len(tri)]
    assert np.allclose(uv[tri],old[at:at+len(tri)])
    uv[tri]=chunk;assert np.max(abs(uv[tri]-chunk))<2e-6
    g.set_accessor(idx,uv);at+=len(tri)
g.save(P/'export/mm6_spi1.glb')
