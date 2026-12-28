"""Assemble the painted and UV-measurement GLBs using exactly the clay animation writer."""
import io,json
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]
def install_meshes(doc,acc,view,g,C,stage):
    W=P/'work'
    L=W/'lod'
    M=W/'maps'
    probe=stage=='uv'
    ramps=None if probe else json.loads((M/'ramps.json').read_text())
    ext='KHR_materials_variants'
    doc['extensionsUsed']=[ext]
    doc['extensions']={ext:dict(variants=[dict(name='m214_'+s) for s in 'abc'])}
    def tex(stem,name,size):
        if probe:
            buf=io.BytesIO()
            Image.new('L',(size,size),128).save(buf,format='PNG')
            data=buf.getvalue()
        else:data=(M/f'{stem}_{name}.png').read_bytes()
        doc['images'].append(dict(name=stem+'_'+name,mimeType='image/png',bufferView=view(data)))
        idx=len(doc['textures'])
        doc['textures'].append(dict(sampler=0,source=idx))
        return dict(index=idx)
    def primitive(v,f,n,w,uv=None,stem=None):
        roles=[]
        if uv is None:
            vi,inv=np.unique(f,return_inverse=True)
            at={}
        else:
            corners=uv.reshape(-1,2).astype('f')*[1,-1]+[0,1]
            key,inv=np.unique(np.c_[f.ravel(),corners],axis=0,return_inverse=True)
            vi=key[:,0].astype(int)
            at=dict(TEXCOORD_0=acc(key[:,1:],'VEC2'),NORMAL=acc(n[vi]@C.T,'VEC3'))
            base=tex(stem,'basecolor',2048 if stem=='m214' else 1024)
            if not probe:
                orm=tex(stem,'orm',1024)
                normal=tex(stem,'normal',1024)
                mask=tex(stem,'region_mask',1024)
            for i,s in enumerate('abc'):
                pbr=dict(baseColorTexture=base,metallicFactor=0,roughnessFactor=1.)
                mat=dict(name=stem+'_'+s,pbrMetallicRoughness=pbr)
                if not probe:
                    pbr.update(metallicRoughnessTexture=orm)
                    mat.update(normalTexture=normal,extras=dict(openyamm_region_mask=mask,
                        openyamm_specular_mask=True,openyamm_specular=1.,openyamm_region_ramps=ramps['tiers'][s]))
                roles.append(dict(variants=[i],material=len(doc['materials'])))
                doc['materials'].append(mat)
        j=np.argsort(-w[vi],axis=1)[:,:4]
        q=np.take_along_axis(w[vi],j,axis=1)
        assert np.allclose(q.sum(1),1) and len(vi)<65536
        j[q==0]=0
        at.update(POSITION=acc(v[vi]@C.T,'VEC3',mm=True),JOINTS_0=acc(j,'VEC4','u1'),WEIGHTS_0=acc(q,'VEC4'))
        out=dict(attributes=at,indices=acc(inv.ravel(),'SCALAR','u2'),material=0)
        if roles:out.update(material=roles[0]['material'],extensions={ext:dict(mappings=roles)})
        print(stem,len(f),len(vi))
        return out
    prims=[]
    for group,stem in [('Body','m214'),('Head','m214_head')]:
        geo=dict(np.load(W/'frozen'/f'geo_{group}.npz'))
        assert np.array_equal(geo['v'],g['v'])
        prims.append(primitive(g['v'],geo['f'],g['n'],g['w'],geo['uv'],stem))
    doc['meshes'].append(dict(name='Elf',primitives=prims))
    if stage!='final':return
    for i in [1,2,3]:
        z=dict(np.load(L/f'lod{i}.npz'))
        prims=[]
        for head in [0,1]:
            k=z['head']==head
            stem=f'far{i}'+('_head' if head else '')
            prims.append(primitive(z['v'],z['f'][k],z['n'],z['w'],z['uv'][k],stem))
        doc['meshes'].append(dict(name=f'Elf_LOD{i}',primitives=prims))
    for i in range(4):
        z=dict(np.load(L/f'shadow{i}.npz'))
        shadow=primitive(z['v'],z['f'],None,z['w'])
        doc['meshes'].append(dict(name=doc['meshes'][i]['name']+'_Shadow',primitives=[shadow]))
    doc['meshes'][0]['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
