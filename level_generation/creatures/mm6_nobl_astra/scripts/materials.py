"""One texture set per part. KHR variants change the four linear OpenYAMM ramps."""
from inputs import *
import json,sys
out=P/'textures'
def texture(glb,stem):
    doc,data=glb.json,glb.bin
    png=(out/(stem+'.png')).read_bytes()
    data.extend(bytes(-len(data)%4))
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(png)))
    data.extend(png)
    index=len(doc['images'])
    doc['images'].append(dict(name=stem,mimeType='image/png',bufferView=len(doc['bufferViews'])-1))
    doc['textures'].append(dict(source=index))
    return dict(index=index)

def paint(glb,parts):
    doc=glb.json
    extension='KHR_materials_variants'
    tiers=json.loads((out/'ramps.json').read_text())
    variants=[dict(name='nobl_'+k) for k in 'abc']
    doc.update(materials=[],images=[],textures=[],extensionsUsed=[extension],extensions={extension:dict(variants=variants)})
    for part,pr in zip(parts,doc['meshes'][0]['primitives'],strict=True):
        pbr=dict(baseColorTexture=texture(glb,part+'_basecolor'),metallicRoughnessTexture=texture(glb,part+'_orm'),
                 metallicFactor=1,roughnessFactor=1)
        normal=texture(glb,part+'_normal')
        extras=dict(openyamm_specular_mask=True,openyamm_specular=1.)
        pr['material']=len(doc['materials'])
        if part=='head':
            pr['extensions']={extension:dict(mappings=[dict(material=pr['material'],variants=[0,1,2])])}
        else:
            extras['openyamm_region_mask']=texture(glb,'runtime_mask' if part=='body' and 'runtime' in sys.argv else part+'_mask')
            pr['extensions']={extension:dict(mappings=[dict(material=pr['material']+k,variants=[k]) for k in range(3)])}
        for k,r in enumerate(tiers[:1] if part=='head' else tiers):
            if part!='head':extras['openyamm_region_ramps']=r
            doc['materials'].append(dict(name='Noble_'+part+'_'+'ABC'[k],pbrMetallicRoughness=pbr,
                normalTexture=normal,extras=extras.copy()))
    doc['buffers'][0]['byteLength']=len(glb.bin)

def uv_for(part):
    a=np.load(W/f'{part}_uv.npz')
    uv=a['uv'].reshape(-1,2).copy()
    uv[:,1]=1-uv[:,1]
    return uv
