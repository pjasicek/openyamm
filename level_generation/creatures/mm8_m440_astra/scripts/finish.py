"""Embed one set per surface and share the body recolour ramps across resolutions."""
from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parents[1]
work=P/'work'
tiers=json.loads((P.parent/'mm8_m440_claude/textures/m440_ramps.json').read_text())
extension='KHR_materials_variants'
def embed(g,prop):
    d=g.d
    d.update(textures=[],images=[])
    if not prop:
        d['extensionsUsed']=[extension]
        d['extensions']={extension:dict(variants=[dict(name=k) for k in tiers['variants']])}
    def add(name):
        data=(work/'paint'/(name+'.png')).read_bytes()
        g.B.extend(bytes(-len(g.B)%4))
        d['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(data)))
        g.B.extend(data)
        d['images'].append(dict(name='m440_'+name,bufferView=len(d['bufferViews'])-1,mimeType='image/png'))
        index=len(d['textures'])
        d['textures'].append(dict(source=index))
        return dict(index=index)
    layouts={}
    for target in (['club'] if prop else ['body','head']):
        pbr=dict(baseColorTexture=add(target+'_color'),metallicRoughnessTexture=add(target+'_orm'),
                 roughnessFactor=1.,metallicFactor=0.)
        maps=dict(pbrMetallicRoughness=pbr,normalTexture=add(target+'_normal'))
        extras=dict(openyamm_specular_mask=True,openyamm_specular=1.)
        index=len(d['materials'])
        if target=='body':
            extras['openyamm_region_mask']=add('body_mask')
            for tier in tiers['variants']:
                ramps=tiers['materials'][0]['ramps'][tier]
                # The shared cloth is darker than the old paint, so fit its new luminance domain.
                ramps[0]['range']=[.002,.225]
                d['materials'].append(dict(name=tier,extras=dict(extras,openyamm_region_ramps=ramps),**maps))
        else:d['materials'].append(dict(name='M440_'+target,extras=extras,**maps))
        layouts[target]=(index,dict(np.load(work/(target+'_uv.npz'))))
    if not prop:d['materials'].append(dict(name='Shadow'))
    return layouts
def primitives(g,layouts,level,data,v,n,j,w,mesh):
    seen=[]
    order=[]
    for target,(index,atlas) in layouts.items():
        use=atlas['level']==level
        take=atlas['idx'][use]
        seen.extend(take)
        uv=atlas['uv'][use].reshape(-1,2).astype('f')
        src=data['f'][take].ravel()
        _,first,faces=np.unique(np.c_[src,uv],axis=0,return_index=True,return_inverse=True)
        idx=src[first]
        assert np.array_equal(idx[faces.ravel()],src)
        assert np.array_equal(uv[first][faces.ravel()],uv)
        att=dict(POSITION=g.add(v[idx],'VEC3',mm=True),NORMAL=g.add(n[idx],'VEC3'),
                 TEXCOORD_0=g.add(uv[first],'VEC2'))
        if target!='club':att.update(JOINTS_0=g.add(j[idx],'VEC4',5123),WEIGHTS_0=g.add(w[idx],'VEC4'))
        p=dict(attributes=att,indices=g.add(faces.ravel(),'SCALAR',5123),material=index)
        if target=='body':
            p['extensions']={extension:dict(mappings=[dict(material=i,variants=[i]) for i in range(3)])}
        mesh['primitives'].append(p)
        order.extend(idx)
    assert np.array_equal(np.sort(seen),np.arange(len(data['f'])))
    return order
