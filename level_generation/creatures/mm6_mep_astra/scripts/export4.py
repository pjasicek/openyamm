"""Preserve the accepted rig candidate and add per-loop attributes and the two painted sets."""
from inputs import np,sys,json,P,work,root,Glb,C
sys.path[:0]=[str(root/'tools'),str(P.parent/'claude_shared')]
from build_actor_lods import merge_shadow,append_accessor
from region_variants import apply_variants
w=work/'s4'
tex=w/'maps'
g=Glb(work/'candidate.glb')
doc=g.json
doc.update(images=[],textures=[],materials=[])
mesh,=doc['meshes']
raw,=mesh['primitives']
mesh['primitives']=[]
d=np.load(work/'bound.npz')
assert np.array_equal(g.accessor(raw['indices']).reshape(-1,3),d['tri'])
attr={k:g.accessor(j) for k,j in raw['attributes'].items()}
assert np.max(abs(attr['POSITION']-d['v']@C))<1e-6

def texture(stem,kind):
    name=stem+'_'+kind
    contents=(tex/(name+'.png')).read_bytes()
    g.bin+=bytes(-len(g.bin)%4)
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(contents)))
    g.bin+=contents
    i=len(doc['images'])
    doc['images'].append(dict(name=name,mimeType='image/png',bufferView=len(doc['bufferViews'])-1))
    doc['textures'].append(dict(source=i))
    return dict(index=i)

def integer(a,typ):
    return append_accessor(doc,g.bin,dict(componentType=5123,type=typ,count=len(a)),a.astype('<u2').tobytes())

for i,(stem,part) in enumerate([('mep','body'),('mep_head','head')]):
    u=np.load(work/f'{part}_uv.npz')
    t=u['which']
    uv=u['uv'].reshape(-1,2)*[1,-1]+[0,1]
    normal=d['normals'][t].reshape(-1,3)@C
    corners,inv=np.unique(np.column_stack((d['tri'][t].ravel(),normal,uv)).astype('f'),axis=0,return_inverse=True)
    ids=corners[:,0].astype(int)
    np.save(w/f'{part}_ids.npy',ids)
    at=dict(POSITION=g.append_accessor(attr['POSITION'][ids],'VEC3'),NORMAL=g.append_accessor(corners[:,1:4],'VEC3'),
            TEXCOORD_0=g.append_accessor(corners[:,4:],'VEC2'),JOINTS_0=integer(attr['JOINTS_0'][ids],'VEC4'),
            WEIGHTS_0=g.append_accessor(attr['WEIGHTS_0'][ids],'VEC4'))
    doc['materials'].append(dict(name=stem+'_a',pbrMetallicRoughness=dict(baseColorTexture=texture(stem,'basecolor'),
         metallicRoughnessTexture=texture(stem,'orm'),metallicFactor=1,roughnessFactor=1),
         normalTexture=texture(stem,'normal'),extras=dict(openyamm_specular_mask=True,openyamm_specular=1.)))
    mesh['primitives'].append(dict(attributes=at,indices=integer(inv.ravel(),'SCALAR'),material=i))
mesh['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
shadow=merge_shadow(doc,g.bin,mesh)
k=shadow['primitives'][0]['attributes']['POSITION']
xyz=g.accessor(k)
doc['accessors'][k].update(min=xyz.min(0).tolist(),max=xyz.max(0).tolist())
doc['meshes'].extend(dict(name=f'Mep_LOD{i}',primitives=[]) for i in [1,2,3])
doc['meshes'].append(shadow)
doc['meshes'].extend(dict(name=f'Mep_Shadow_LOD{i}',primitives=[]) for i in [1,2,3])
doc['buffers'][0]['byteLength']=len(g.bin)
g.write(w/'paint.glb')
apply_variants(w/'paint.glb',w/'Mep.glb',tex/'mep_ramps.json')
