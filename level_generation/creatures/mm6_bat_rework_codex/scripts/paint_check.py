"""Follow identical surface samples through the approved and candidate UVs, including small facial triangles."""
from common import OLD,OUT,P,Model,Glb,save,sha
from glb import Glb as Maps
from texlib import bilinear
from surface import surfaces
import numpy as np
rng=np.random.default_rng(19)
a,b=[Maps(f) for f in [OLD,OUT]]
results={}
for lev in range(4):
    p=a.doc['meshes'][lev]['primitives'][0]
    tri=a.accessor(p['indices']).reshape(-1,3)
    q=b.doc['meshes'][lev]['primitives'][0]
    assert np.array_equal(tri,b.accessor(q['indices']).reshape(-1,3))
    uv=[g.accessor(pr['attributes']['TEXCOORD_0'])[tri] for g,pr in [(a,p),(b,q)]]
    v=a.accessor(p['attributes']['POSITION'])[tri];xyz=v.mean(1)
    w=rng.dirichlet([1,1,1],(len(tri),16))
    samples=[(corners[:,None]*w[:,:,:,None]).sum(2).reshape(-1,2) for corners in uv]
    mat=a.doc['materials'][p['material']]
    slot=mat['pbrMetallicRoughness']['baseColorTexture']['index']
    region=mat['extras']['openyamm_region_mask']['index']
    color,mask=[[bilinear(np.array(g.image(g.doc['textures'][idx]['source'])),s) for g,s in zip([a,b],samples)] for idx in [slot,region]]
    ar3=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
    density=[]
    for u in uv:
        e=u[:,1:]-u[:,:1]
        ar2=abs(e[:,0,0]*e[:,1,1]-e[:,0,1]*e[:,1,0])
        density.append(np.sqrt(ar2/np.maximum(ar3,1e-14))*a.image(a.doc['textures'][slot]['source']).width)
    stats={}
    for name,ids in [('all',np.ones(len(tri),bool)),('face',(abs(xyz[:,0])<.095)&(xyz[:,2]>.14)),('membrane',abs(xyz[:,0])>.17)]:
        pick=ids.repeat(16)
        def label(m):
            # Mask red and green drive wing and coat ramps; unpainted region keeps its native colour.
            return np.where(m[:,:2].max(1)>127,m[:,:2].argmax(1)+1,0)
        stats[name]=dict(surface_samples=int(pick.sum()),base_rgb_mae=float(abs(color[0]-color[1])[pick,:3].mean()),
             ramp_label_agreement_pct=float(100*np.mean(label(mask[0])[pick]==label(mask[1])[pick])),
             texels_per_median_m=[float(np.median(d[ids])) for d in density])
    results[lev]=stats
save(P/'review/paint-fidelity.json',dict(before=sha(OLD),after=sha(OUT),per_triangle_samples=16,levels=results))
