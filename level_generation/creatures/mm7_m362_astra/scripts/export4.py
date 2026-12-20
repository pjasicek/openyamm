"""Export original loop attributes on the exact frozen skin and half-frame tracks."""
import candidate as rig
from ramps import *
import region_variants as rv
sys.path.insert(0,str(P.parents[2]/'tools'))
from build_actor_lods import merge_shadow
out=work/'s4'
g,doc=rig.g,rig.doc
doc.update(images=[],textures=[],materials=[])
def texture(stem,kind):
    name=stem+'_'+kind
    contents=(maps/(name+'.png')).read_bytes()
    g.bin+=bytes(-len(g.bin)%4)
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(contents)))
    g.bin+=contents
    i=len(doc['images'])
    doc['images'].append(dict(name=name,mimeType='image/png',bufferView=len(doc['bufferViews'])-1))
    doc['textures'].append(dict(source=i))
    return dict(index=i)

def add_set(stem,name,v,f,normals,uv):
    uv=uv.reshape(-1,2)*[1,-1]+[0,1]
    n=normals.reshape(-1,3)@rig.C
    corners,inv=np.unique(np.column_stack((f.ravel(),n,uv)).astype('f'),axis=0,return_inverse=True)
    ids=corners[:,0].astype(int)
    assert len(ids)<65536 and np.max(abs(np.linalg.norm(corners[:,1:4],axis=1)-1))<.0001
    a=dict(POSITION=rig.acc(v[ids]@rig.C,'VEC3'),NORMAL=rig.acc(corners[:,1:4],'VEC3'),
           TEXCOORD_0=rig.acc(corners[:,4:],'VEC2'))
    W=rig.m['weights'][ids].clip(0,1)
    j=np.argsort(-W,axis=1)[:,:4]
    w=np.take_along_axis(W,j,axis=1)
    assert np.allclose(w.sum(1),1)
    a.update(JOINTS_0=rig.acc(j,'VEC4',True),WEIGHTS_0=rig.acc(w,'VEC4'))
    i=len(doc['materials'])
    doc['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=texture(stem,'basecolor'),
        metallicRoughnessTexture=texture(stem,'orm'),metallicFactor=0,roughnessFactor=1),
        normalTexture=texture(stem,'normal'),extras=dict(openyamm_specular=0.)))
    p=dict(attributes=a,indices=rig.acc(inv.ravel(),'SCALAR',True),material=i)
    doc['meshes'][0]['primitives'].append(p)
    np.save(out/(name+'_ids.npy'),ids)
    print(name,len(f),len(ids))
def finish(node):
    base=doc['meshes'][0]
    base['extras']=dict(openyamm_lods=[1,2,3])
    doc['meshes'].extend(dict(name=f'{node}_LOD{i}',primitives=[]) for i in [1,2,3])
    if node=='M362':
        base['extras']['openyamm_shadow_lods']=[4,5,6,7]
        shadow=merge_shadow(doc,g.bin,base)
        k=shadow['primitives'][0]['attributes']['POSITION']
        xyz=g.accessor(k)
        doc['accessors'][k].update(min=xyz.min(0).tolist(),max=xyz.max(0).tolist())
        doc['meshes'].append(shadow)
        doc['meshes'].extend(dict(name=f'M362_LOD{i}_Shadow',primitives=[]) for i in [1,2,3])
    doc['buffers'][0]['byteLength']=len(g.bin)
    g.write(out/f'{node}.glb')

assert np.allclose(data['v']*1000,rig.V,atol=.0002)
assert np.allclose(data['W'],rig.m['weights'])
for i,(stem,name) in enumerate([('body','Townsman'),('head','TownsmanHead')]):
    m=data['head']==i
    add_set(stem,name,data['v'],tri[m],data['normals'][m],data['uv'][m])
finish('M362')
rv.apply_variants(out/'M362.glb',out/'tiers.glb',maps/'ramps.json')
