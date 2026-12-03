"""Measure final textured triangles against the original surface, including actual native tier ramps."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles
from glb import Glb
from texlib import bilinear
from PIL import Image,ImageDraw
src=Glb(P/'work/before_rework/mm6_hrp.glb');dst=Glb(P/'export/mm6_hrp.glb')
weights=np.random.default_rng(1).dirichlet(np.ones(3),12)
def variants(pr):
    r=[pr['material']]*3
    for m in pr.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
        for i in m['variants']:r[i]=m['material']
    return r
def material(g,mi,uv):
    m=g.doc['materials'][mi];tex=g.doc['textures']
    def fetch(idx):return bilinear(np.asarray(g.image(tex[idx]['source']).convert('RGB'),dtype='f4'),uv)/255
    col=fetch(m['pbrMetallicRoughness']['baseColorTexture']['index'])
    extras=m.get('extras',{});mask=extras.get('openyamm_region_mask')
    if not mask:return col
    ramp=extras['openyamm_region_ramps'][0];linear=np.where(col<.04045,col/12.92,((col+.055)/1.055)**2.4)
    t=np.clip((linear@[.2126,.7152,.0722]-ramp['range'][0])/np.ptp(ramp['range']),0,1)*15
    a=np.floor(t).astype(int);b=np.minimum(a+1,15);r=np.array(ramp['colors']);frac=(t-a)[:,None]
    amount=fetch(mask['index'])[:,:1]
    result=linear*(1-amount)+(r[a]*(1-frac)+r[b]*frac)*amount
    return np.where(result<.0031308,12.92*result,1.055*np.maximum(0,result)**(1/2.4)-.055)
def surf(g,pr):
    at=pr['attributes'];tr=g.accessor(pr['indices']).reshape(-1,3)
    return [g.accessor(at[k])[tr] for k in ('POSITION','NORMAL','TEXCOORD_0')]
stats={}
for lod in range(4):
 for part,(sp,dp) in enumerate(zip(src.doc['meshes'][0]['primitives'],dst.doc['meshes'][lod]['primitives'])):
    sx,sn,su=surf(src,sp);tx,tn,tu=surf(dst,dp)
    pts=np.einsum('sk,fkc->fsc',weights,tx).reshape(-1,3)
    normals=np.einsum('sk,fkc->fsc',weights,tn).reshape(-1,3)
    newuv=np.einsum('sk,fkc->fsc',weights,tu).reshape(-1,2)
    n=sn.mean(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-10)
    tree=cKDTree(sx.mean(1));old=[]
    for a in range(0,len(pts),3000):
        q=pts[a:a+3000];nb=tree.query(q,k=28)[1];tris=sx[nb].reshape(-1,3,3)
        cp,bc=closest_on_triangles(np.repeat(q,28,axis=0),*tris.transpose(1,0,2))
        d=np.linalg.norm(cp.reshape(-1,28,3)-q[:,None],axis=-1)
        score=d+.012*(1-np.einsum('nk,njk->nj',normals[a:a+len(q)],n[nb])).clip(0,2)
        j=score.argmin(1);i=np.arange(len(q))
        old.extend((su[nb[i,j]]*bc.reshape(-1,28,3)[i,j,:,None]).sum(1))
    areas=np.linalg.norm(np.cross(tx[:,1]-tx[:,0],tx[:,2]-tx[:,0]),axis=1)/2
    for tier,(a,b) in enumerate(zip(variants(sp),variants(dp))):
        x=material(src,a,np.array(old));y=material(dst,b,newuv)
        delta=np.linalg.norm(x-y,axis=1)*255
        err=delta.reshape(len(tx),-1).mean(1)
        stats[f'{lod}_{part}_{tier}']=dict(mean_rgb_l2=float(np.average(err,weights=areas)),p99_rgb_l2=float(np.percentile(err,99)),cm2_above_40_median_channel_error=float(areas[np.median((np.abs(x-y)*255).mean(1).reshape(len(tx),-1),axis=1)>40].sum()*10000))
(P/'review/colour_drift.json').write_text(json.dumps(stats,indent=2))
