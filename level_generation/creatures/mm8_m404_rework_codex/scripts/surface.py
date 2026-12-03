"""Measure corresponding surface samples in the original and transferred paint, including tangent normals."""
from common import *
from PIL import Image
from scipy import ndimage
import io,hashlib,yaml
def samples(g,pr,bary):
    a=pr['attributes'];ii=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    uv=g.accessor(a['TEXCOORD_0'])[ii];xyz=g.accessor(a['POSITION'])[ii];du=uv[:,1:]-uv[:,:1];dp=xyz[:,1:]-xyz[:,:1]
    normal=unit(np.cross(dp[:,0],dp[:,1]));sgn=np.where(np.linalg.det(du)<0,-1.,1.)
    tangent=unit((du[:,1,1,None]*dp[:,0]-du[:,0,1,None]*dp[:,1])*sgn[:,None])
    tf=np.stack([tangent,np.cross(normal,tangent)*sgn[:,None],normal],axis=2)
    mat=g.json['materials'][pr['material']];pbr=mat['pbrMetallicRoughness'];out={}
    tc=(np.einsum('bc,fcd->fbd',bary,uv)).reshape(-1,2)
    for k,slot in [('colour',pbr['baseColorTexture']),('spec_rough_metal',pbr['metallicRoughnessTexture']),('normal',mat['normalTexture']),('mask',mat['extras']['openyamm_region_mask'])]:
        im=g.json['images'][g.json['textures'][slot['index']]['source']];bv=g.json['bufferViews'][im['bufferView']];px=np.asarray(Image.open(io.BytesIO(g.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGB')).astype('f')
        h,w=px.shape[:2];c=[tc[:,1]*h-.5,tc[:,0]*w-.5]
        v=np.stack([ndimage.map_coordinates(chan,c,order=1,mode='nearest') for chan in px.transpose(2,0,1)],axis=1).reshape(len(ii),len(bary),3)
        if k=='normal':v=unit(np.einsum('fij,fbj->fbi',tf,unit(v/127.5-1)))
        out[k]=v
    return xyz.mean(1),out
g0,g1=Glb(BODY),Glb(EXPORT);result={}
for l in range(4):
    p,q=[g.json['meshes'][l]['primitives'][0] for g in (g0,g1)]
    bary=np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]])
    pos,a=samples(g0,p,bary);_,b=samples(g1,q,bary);x,y,z=pos.T
    result[l]={}
    for reg,mask in [('all',y>-10),('face',y>1.6),('hands',(abs(x)>.42)&(y>.76)&(y<1.17)),('chest',(abs(x)<.14)&(y>1.30)&(y<1.5))]:
        stats={}
        for k in a:
            if k=='normal':err=np.degrees(np.arccos(np.clip(np.sum(a[k][mask]*b[k][mask],axis=-1),-1,1)))
            else:err=np.abs(a[k][mask]-b[k][mask]).max(-1)
            stats[k+'_p50_p95_p99']=np.percentile(err,[50,95,99])
        result[l][reg]=stats
    ia=g0.json['extensions']['KHR_materials_variants'];ib=g1.json['extensions']['KHR_materials_variants'];assert ia==ib
    for name,pmap in [(g0,p),(g1,q)]:
        mapping=pmap['extensions']['KHR_materials_variants']['mappings']
        ramp=[name.json['materials'][v['material']]['extras']['openyamm_region_ramps'] for v in mapping]
        if name is g0:prev=ramp
        else:assert ramp==prev
save(ROOT/'review/paint-metrics.json',result)
