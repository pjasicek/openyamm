"""Sample the GLB directly, including both region ramps and the separate held item."""
import io
from PIL import Image
from common import *
from palettes import swatches
from scipy.ndimage import map_coordinates
def pixels(g,index):
    source=g.j['textures'][index]['source']
    b=g.j['bufferViews'][g.j['images'][source]['bufferView']]
    a=b.get('byteOffset',0)
    return Image.open(io.BytesIO(g.b[a:a+b['byteLength']])).convert('RGB')
def tap(arr,uv):
    coords=(uv[:,::-1]*arr.shape[:2]-.5).T
    return np.stack([map_coordinates(c,coords,order=1,mode='nearest') for c in arr.transpose(2,0,1)],1)
class Shader:
    def __init__(self,g,level,debug=None):
        self.data=[]
        uv=[];labels=[]
        self.look=list(swatches).index(58)
        self.shadow=level>=4
        if self.shadow:return
        for mesh,lev in [(g,level),(cg,level)]:
            for p in mesh.j['meshes'][lev]['primitives']:
                uv.append(mesh.acc(p['attributes']['TEXCOORD_0']))
                labels.extend([len(self.data)]*len(uv[-1]))
                def texture(i):
                    return np.asarray(pixels(mesh,i['index']),np.float32)/255
                mat=mesh.j['materials'][p['material']]
                ext=mat.get('extras',{})
                base=texture(mat['pbrMetallicRoughness']['baseColorTexture'])**2.2
                nrm=texture(mat['normalTexture'])*2-1 if 'normalTexture' in mat else None
                mask=ramps=None
                if debug and mesh is g:
                    base=(np.array(Image.open(P/'review/stop_b'/(('head' if len(uv)==2 else 'body')+'_'+debug+'.png')))/255)**2.2
                    nrm=None
                elif 'openyamm_region_mask' in ext:
                    mask=texture(ext['openyamm_region_mask'])
                    maps=p['extensions']['KHR_materials_variants']['mappings']
                    ramps=[mesh.j['materials'][m['material']]['extras']['openyamm_region_ramps'] for m in maps]
                self.data.append((base,nrm,mask,ramps))
        self.uv=np.vstack(uv)
        self.labels=np.array(labels)
    def sample(self,v,n,q,bary):
        if self.shadow:return np.full_like(n,.025),n
        src=self.uv[q]
        uv=np.einsum('va,vab->vb',bary,src)
        rgb=np.empty_like(n)
        pert=np.zeros_like(n)
        which=self.labels[q[:,0]]
        for k,(base,nrm,mask,ramps) in enumerate(self.data):
            ids=which==k
            if not ids.any():continue
            u=uv[ids]
            c=tap(base,u)
            if mask is not None:
                m=tap(mask,u)
                y=c@[.2126,.7152,.0722]
                for channel,r in enumerate(ramps[self.look]):
                    lo,hi=r['range']
                    t=np.clip((y-lo)/(hi-lo),0,1)*15
                    i=t.astype(int).clip(0,14)
                    rc=np.asarray(r['colors'])
                    c+=(rc[i]+(rc[i+1]-rc[i])*(t-i)[:,None]-c)*m[:,channel,None]
            rgb[ids]=c
            pert[ids]=tap(nrm,u) if nrm is not None else [0,0,1]
        a,b,c=v[q].transpose(1,0,2)
        u,t,r=src.transpose(1,0,2)
        tx,ty=(t-u).T;rx,ry=(r-u).T
        tangent=unit(ry[:,None]*(b-a)-ty[:,None]*(c-a))*np.sign(tx*ry-ty*rx)[:,None]
        tangent=unit(tangent-(tangent*n).sum(1,keepdims=True)*n)
        bit=unit(np.cross(n,tangent))*np.sign(tx*ry-ty*rx)[:,None]
        out=unit(n*pert[:,2:]+tangent*pert[:,:1]-bit*pert[:,1:2])
        return rgb,out
