"""Preview the embedded maps at the chosen tier. glTF +Y and linear luminance ramps."""
from read import *
from PIL import Image
from io import BytesIO
from functools import lru_cache
import numpy as np
@lru_cache(maxsize=32)
def load(glb,idx):
    im=glb.j['images'][glb.j['textures'][idx]['source']]
    v=glb.j['bufferViews'][im['bufferView']]
    k=v.get('byteOffset',0)
    return np.asarray(Image.open(BytesIO(glb.b[k:k+v['byteLength']])).convert('RGB'))
@lru_cache(maxsize=24)
def maps(glb,idx):
    m=glb.j['materials'][idx]
    bc=load(glb,m['pbrMetallicRoughness']['baseColorTexture']['index'])/np.float32(255)
    e=m['extras']
    if 'openyamm_region_mask' in e:
        mask=load(glb,e['openyamm_region_mask']['index'])
        lum=(bc**2.2)@np.array([.2126,.7152,.0722],'f4')
        for k,ramp in enumerate(e['openyamm_region_ramps']):
            hit=mask[:,:,k]>0
            lo,hi=ramp['range']
            s=(np.clip((lum[hit]-lo)/(hi-lo),0,1)*15)[:,None]
            j=np.minimum(s.astype(int),14)
            color=np.array(ramp['colors'])
            dye=color[j[:,0]]*(1-s+j)+color[j[:,0]+1]*(s-j)
            w=mask[hit,k,None]/255.
            bc[hit]=((1-w)*bc[hit]**2.2+w*dye)**(1/2.2)
    normal=load(glb,m['normalTexture']['index']) if 'normalTexture' in m else None
    return bc,normal
def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=1)[:,None],1.e-10)
def material_id(p,tier):
    for group in p.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
        if tier in group['variants']:return group['material']
    return p['material']
def surface(indices,tier,parts):
    def shader(v,f,idx,bc,n):
        c=np.zeros_like(n)
        for glb,p,ix,uv in parts:
            t=ix[indices[idx]]
            use=t>=0
            if not np.any(use):continue
            co,nm=maps(glb,material_id(p,tier))
            st=uv[t[use]]
            x,y=np.clip((np.einsum('ijk,ij->ik',st,bc[use])*len(co)).astype(int),0,len(co)-1).T
            c[use]=co[y,x]
            if nm is None:continue
            tan,bitan=tangent(v[f[idx[use]]],st)
            z=n[use]
            b1=normalize(np.cross(z,tan))
            t1=np.cross(b1,z)
            b1*=np.sign((bitan*b1).sum(1))[:,None]
            a,b,d=(nm[y,x].astype(float)/127.5-1).T
            n[use]=normalize(t1*a[:,None]+b1*b[:,None]+z*d[:,None])
        return c,n
    return shader
def tangent(v,uv):
    v1=v[:,1]-v[:,0];v2=v[:,2]-v[:,0]
    u1,a=(uv[:,1]-uv[:,0]).T
    u2,b=(uv[:,2]-uv[:,0]).T
    sign=np.sign(u1*b-u2*a)[:,None]
    return (v1*b[:,None]-v2*a[:,None])*sign,(v2*u1[:,None]-v1*u2[:,None])*sign
@lru_cache(maxsize=1)
def base():
    parts=[]
    for glb,sets in [(g,['Body','Head']),(b,['Bow'])]:
        for p,q in zip(glb.j['meshes'][0]['primitives'],sets):
            data=np.load(P/'work/uv'/f'{q}.npz')
            ix=np.full(len(F),-1)
            ix[data['ix']]=np.arange(len(data['ix']))
            parts.append((glb,p,ix,data['uv']))
    return parts
