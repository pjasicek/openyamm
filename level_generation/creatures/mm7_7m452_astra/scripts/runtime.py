"""Two primitives for the body, one for the weapon. Each LOD has a single set of shared images."""
from pathlib import Path
import numpy as np
import fast,json
P=Path(__file__).resolve().parents[1]
W=P/'work'
T=P/'textures'
EXT='KHR_materials_variants'
def build(doc,prop,final,view,acc,C):
    ramps=json.loads((T/'7m452_ramps.json').read_text())
    if not prop:
        doc['extensionsUsed']=[EXT]
        doc['extensions']={EXT:dict(variants=[dict(name=r['skin']) for r in ramps])}
    def image(part,role):
        src=T/f'{part}_{role}.png'
        idx=len(doc['images'])
        doc['images'].append(dict(name=src.stem,mimeType='image/png',bufferView=view(src.read_bytes())))
        doc['textures'].append(dict(source=idx))
        return dict(index=idx)
    def material(part):
        i=len(doc['materials'])
        pbr=dict(baseColorFactor=[1,1,1,1],baseColorTexture=image(part,'basecolor'),
                 metallicRoughnessTexture=image(part,'orm'),metallicFactor=1,roughnessFactor=1)
        n=image(part,'normal')
        if prop:
            doc['materials'].append(dict(name=part,pbrMetallicRoughness=pbr,normalTexture=n))
            return dict(material=i)
        mask=image(part,'region_mask')
        for r in ramps:
            doc['materials'].append(dict(name=part+'_'+r['skin'],pbrMetallicRoughness=pbr,normalTexture=n,
                extras=dict(openyamm_region_mask=mask,openyamm_region_ramps=r['ramps'])))
        mapping=[dict(material=i+j,variants=[j]) for j in range(len(ramps))]
        return dict(material=i,extensions={EXT:dict(mappings=mapping)})
    meshes=[]
    name='Billhook' if prop else 'Goblin'
    source='bill' if prop else 'rig'
    for l in range(8 if final else 1):
        shadow=l>=4
        suffix=f'_LOD{l%4}' if l%4 else ''
        mesh=dict(name=name+suffix+('_Shadow' if shadow else ''),primitives=[])
        meshes.append(mesh)
        p=W/(source+('_shadow'+str(l-4) if shadow else suffix)+'.npz')
        g=np.load(p)
        v,f,w=g['v'],g['f'],g['w']
        normal=fast.vnormals(v,f)
        rot=np.eye(3) if prop else C
        for part in (['shadow'] if shadow else ['bill'] if prop else ['head','body']):
            if shadow:
                ids=np.arange(len(v))
                tri=f
                mat={k:meshes[0]['primitives'][0][k] for k in ('material','extensions') if k in meshes[0]['primitives'][0]}
            else:
                d=np.load(W/f'{part}{suffix}_uv.npz')
                a=d['which']
                assert np.array_equal(v[f[a]],d['pos'])
                uv=d['uv'].astype('f4')
                uv[:,:,1]=1-uv[:,:,1]
                points,tri=np.unique(np.c_[f[a].ravel(),uv.reshape(-1,2)],axis=0,return_inverse=True)
                ids=points[:,0].astype(int)
                mat=material(part+suffix)
            n=normal[ids]@rot.T
            assert np.min(np.linalg.norm(n,axis=1))>.97 and len(ids)<65535
            attr=dict(POSITION=acc(v[ids]@rot.T,'VEC3',mm=True),NORMAL=acc(n,'VEC3'))
            if not shadow:attr['TEXCOORD_0']=acc(points[:,1:],'VEC2')
            if not prop:
                bones=np.argsort(-w[ids],axis=1)[:,:4]
                weights=np.take_along_axis(w[ids],bones,1).clip(0,1)
                bones[weights==0]=0
                weights/=weights.sum(1,keepdims=True)
                attr.update(JOINTS_0=acc(bones,'VEC4','u1'),WEIGHTS_0=acc(weights,'VEC4'))
            mesh['primitives'].append(dict(attributes=attr,indices=acc(tri.ravel(),'SCALAR','u2'),**mat))
        print(mesh['name'],len(f))
    if final:meshes[0]['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
    doc['meshes']=meshes
