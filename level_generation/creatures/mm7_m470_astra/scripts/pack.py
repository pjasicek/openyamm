"""One skinned mesh per level, common skeleton, separate simplified shadow meshes. Without far levels in work/claude/lod it writes the near model alone (STOP B)."""
from shape import *
import json
from PIL import Image
ld=W/'lod'
maps=W/'maps'
def build(doc,blob,acc):
    doc.update(images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)])
    def tex(stem,suffix):
        name=stem+'_'+suffix
        data=(maps/(name+'.png')).read_bytes()
        blob.extend(bytes(-len(blob)%4))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data)))
        blob.extend(data)
        j=len(doc['images'])
        doc['images'].append(dict(name=name,mimeType='image/png',bufferView=len(doc['bufferViews'])-1))
        doc['textures'].append(dict(source=j,sampler=0))
        return dict(index=j)
    def material(stem):
        m=dict(name=stem,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=1,
               baseColorTexture=tex(stem,'basecolor'),metallicRoughnessTexture=tex(stem,'orm')),
               normalTexture=tex(stem,'normal'),extras=dict(openyamm_specular_mask=True,openyamm_specular=1.))
        if stem!='Body':
            m.update(emissiveFactor=[1.,1.,1.],emissiveTexture=tex(stem,'emission'))
        doc['materials'].append(m)
        return len(doc['materials'])-1
    def primitive(v,f,n,w,mat,uv=None):
        keys=f.ravel()[:,None]
        if uv is not None:keys=np.c_[keys,uv.reshape(-1,2)]
        q,idx=np.unique(keys,axis=0,return_inverse=True)
        vi=q[:,0].astype(int)
        assert np.allclose(np.linalg.norm(n[vi],axis=1),1.,atol=.001)
        j=np.argsort(-w[vi],axis=1)[:,:4]
        weight=np.take_along_axis(w[vi],j,axis=1)
        assert np.allclose(weight.sum(1),1) and len(vi)<65536
        at=dict(POSITION=acc(v[vi],'VEC3',mm=True),NORMAL=acc(n[vi],'VEC3'),
                TEXCOORD_0=acc(q[:,1:] if uv is not None else np.zeros((len(q),2)),'VEC2'),
                JOINTS_0=acc(j,'VEC4','u1'),WEIGHTS_0=acc(weight,'VEC4'))
        return vi,dict(attributes=at,material=mat,indices=acc(idx.ravel(),'SCALAR','u2'))
    prims=[]
    order=[]
    for stem in ('Body','Head'):
        q=np.load(W/f'geo_{stem}.npz')
        vi,p=primitive(verts*.001,q['ri'],np.load(W/'normals.npy'),skin,material(stem),q['uv']*[1,-1]+[0,1])
        order.extend(vi)
        prims.append(p)
    np.save(W/'order.npy',order)
    doc['meshes'].append(dict(name='Ghoul',primitives=prims))
    if not (ld/'lod1.npz').exists(): return
    doc['meshes'][0]['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
    for kind in ('lod','shadow'):
        for i in range(int(kind=='lod'),4):
            q=np.load(ld/f'{kind}{i}.npz')
            mat,uv=(material('Far'+str(i)),np.load(ld/f'uv{i}.npy')) if kind=='lod' else (0,None)
            vi,p=primitive(q['v'],q['f'],q['n'],q['w'],mat,uv)
            name='Ghoul'+(f'_LOD{i}' if i else '')+('_Shadow' if kind=='shadow' else '')
            doc['meshes'].append(dict(name=name,primitives=[p]))
            print(name,len(q['f']))
