"""Preserve clay animation and bind matrices and replace only render primitives."""
from bake import W,P,D
from compact import compact
from glblib import Glb
import numpy as np
import json
L=W/'lod'
L.mkdir(exist_ok=True)
K=(177.1/107.88625268173915)/float(np.load(D/'height.npy'))
C=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
ramps=json.loads((W/'ramps.json').read_text())
variant='KHR_materials_variants'
names=dict(body='mm6_natf',blade='mm6_natf_blade_astra',shield='mm6_natf_shield_astra')
def tex(g,path):
    blob=path.read_bytes()
    g.B.extend(bytes(-len(g.B)%4))
    i=len(g.d['images'])
    g.d['images'].append(dict(name=path.stem,mimeType='image/png',bufferView=len(g.d['bufferViews'])))
    g.d['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(blob)))
    g.B.extend(blob)
    g.d['textures'].append(dict(source=i))
    return dict(index=i)
def materials(g,stem,metal,dye=True):
    ids=[]
    for kind in ['basecolor','normal','orm']+(['mask'] if dye else []):
        ids.append(tex(g,W/'maps'/f'{stem}_{kind}.png'))
    mat=len(g.d['materials'])
    for tier,stops in ramps.items():
        extras=dict(openyamm_specular_mask=True,openyamm_specular=1.)
        if dye:extras.update(openyamm_region_mask=ids[3],openyamm_region_ramps=stops)
        g.d['materials'].append(dict(name=stem+'_'+tier,extras=extras,normalTexture=ids[1],
            pbrMetallicRoughness=dict(baseColorTexture=ids[0],metallicRoughnessTexture=ids[2],
                                      metallicFactor=int(metal),roughnessFactor=1.)))
        if not dye:break
    if not dye:return dict(material=mat)
    return dict(material=mat,extensions={variant:dict(mappings=[dict(material=mat+i,variants=[i]) for i in range(3)])})
def primitive(g,v,f,n,uv,j=None,w=None):
    assert np.isfinite(v).all() and f.max()<65535
    attrs=dict(POSITION=g.add(v,'VEC3',mm=True),NORMAL=g.add(n,'VEC3'),TEXCOORD_0=g.add(uv,'VEC2'))
    if j is not None:
        attrs.update(JOINTS_0=g.add(j,'VEC4',5121),WEIGHTS_0=g.add(w,'VEC4'))
    return dict(attributes=attrs,indices=g.add(f.reshape(-1,1),'SCALAR',5123))
def build(model):
    skin=model=='body'
    g=Glb(P/f'export/{names[model]}.glb')
    g.d.update(images=[],textures=[],materials=[])
    if model!='blade':
        g.d.update(extensionsUsed=[variant],extensions={variant:dict(variants=[dict(name=k) for k in ramps])})
    m=g.d['meshes'][0]
    m['primitives']=[]
    meta={}
    for which in (['Body','Head'] if skin else ['Gear']):
        q=dict(np.load(D/f'geo_{which}.npz'))
        edit=dict(np.load(D/'edit.npz')) if (D/'edit.npz').exists() else {}
        if which+'|keep' in edit:
            # finish_faces.py, gear_faces.py: what nobody sees is left out, what shows after all is added
            for key in ['f','uv','n','lab']:
                q[key]=q[key][edit[which+'|keep']]
                if which+'|'+key in edit:q[key]=np.concatenate([q[key],edit[which+'|'+key]])
        ok=np.ones(len(q['f']),bool) if skin else np.char.startswith(q['lab'],model+'.')
        corner=q['f'][ok].ravel()
        uv=q['uv'][ok].reshape(-1,2)*[1,-1]+[0,1]
        normal=q['n'][ok].reshape(-1,3)
        _,k,f=np.unique(np.c_[corner,normal.round(6),uv],axis=0,return_index=True,return_inverse=True)
        vi=corner[k]
        v=q['v'][vi]*K
        j=w=None
        n=normal[k]
        if skin:
            v=v@C.T
            n=n@C.T
            weights=np.load(D/'rig.npz')['w'][vi]
            j=np.argsort(-weights,axis=1)[:,:4]
            w=np.take_along_axis(weights,j,axis=1)
            w/=w.sum(1,keepdims=True)
            j[w==0]=0
        p=primitive(g,v,f,n,uv[k],j,w)
        p.update(materials(g,'natf_'+which.lower(),which=='Body',model!='blade'))
        m['primitives'].append(p)
        meta[which+'_lab']=q['lab'][ok]
        meta[which+'_vi']=vi
    np.savez(L/f'{model}_index.npz',**meta)
    g.B=compact(g.d,g.B)
    g.write(L/f'{model}.glb')
    print(model,len(g.B))
if __name__=='__main__':
    for model in names:build(model)
