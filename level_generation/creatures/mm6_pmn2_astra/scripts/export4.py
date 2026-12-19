"""Pack the frozen half-frame curves and the exact loop attributes of the painted master."""
import io
import candidate as rig
from regions import *
import surface5
from texels import sample
from pigment import collar_wool
from scipy.ndimage import distance_transform_edt
sys.path.insert(0,str(root/'tools'))
from build_actor_lods import merge_shadow
out=P/'work/s4'
out.mkdir(exist_ok=True)
levels=json.loads((P/'scripts/runtime_levels.json').read_text())
cfg=json.loads((tex/'pmn2_ramps.json').read_text())
surface5.dyes(cfg,levels,out)
(out/'dyes.json').write_text(json.dumps(cfg,indent=2))
g,doc=rig.g,rig.doc
doc.update(images=[],textures=[],materials=[])
def texture(stem,kind):
    name=stem+'_'+kind
    path=(out if name=='pmn2_normal' else tex)/(name+'.png')
    contents=path.read_bytes()
    if kind=='basecolor' and stem!='pmn2_staff':
        part='body' if stem=='pmn2' else 'head'
        rgb=np.array(Image.open(path))
        face,xyz,valid=sample(part,len(rgb))
        tags=parts[np.load(work/f'{part}_uv.npz')['which']]
        gain=np.ones(len(tags))
        for key,regions in levels['regions'].items():
            gain[np.isin(tags,regions)]=levels[key]
        gain=gain[face]
        if part=='body':
            # Keep the dyed collar's substrate aligned with the neck before applying the wool ramp.
            collar=tags[face]=='Collar'
            gain[collar]=1+(levels['skin']-1)*(1-collar_wool(*xyz[collar].T))
        img=(rgb*gain[...,None]).round().clip(0,255).astype('u1')
        if part=='body':
            normal=surface5.surface(img,np.array(Image.open(tex/'pmn2_normal.png')),levels)
            Image.fromarray(normal).save(out/'pmn2_normal.png')
        idx=distance_transform_edt(~valid,return_distances=False,return_indices=True)
        stream=io.BytesIO()
        Image.fromarray(img[tuple(idx)]).save(stream,'PNG')
        contents=stream.getvalue()
    g.bin+=bytes(-len(g.bin)%4)
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(contents)))
    g.bin+=contents
    i=len(doc['images'])
    doc['images'].append(dict(name=name,mimeType='image/png',bufferView=len(doc['bufferViews'])-1))
    doc['textures'].append(dict(source=i))
    return dict(index=i)

def add_set(stem,name,v,f,normals,uv,skin=True):
    uv=uv.reshape(-1,2)*[1,-1]+[0,1]
    n=normals.reshape(-1,3)@rig.C
    corners,inv=np.unique(np.column_stack((f.ravel(),n,uv)).astype('f'),axis=0,return_inverse=True)
    ids=corners[:,0].astype(int)
    assert len(ids)<65536 and np.max(abs(np.linalg.norm(corners[:,1:4],axis=1)-1))<.0001
    a=dict(POSITION=rig.acc(v[ids]@rig.C,'VEC3'),NORMAL=rig.acc(corners[:,1:4],'VEC3'),
           TEXCOORD_0=rig.acc(corners[:,4:],'VEC2'))
    if skin:
        W=rig.m['weights'][ids].clip(0,1)
        j=np.argsort(-W,axis=1)[:,:4]
        w=np.take_along_axis(W,j,axis=1)
        assert np.allclose(w.sum(1),1)
        a.update(JOINTS_0=rig.acc(j,'VEC4',True),WEIGHTS_0=rig.acc(w,'VEC4'))
    i=len(doc['materials'])
    doc['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=texture(stem,'basecolor'),
        metallicRoughnessTexture=texture(stem,'orm'),metallicFactor=1,roughnessFactor=1),
        normalTexture=texture(stem,'normal'),extras=dict(openyamm_specular_mask=True,openyamm_specular=1.)))
    p=dict(attributes=a,indices=rig.acc(inv.ravel(),'SCALAR',True),material=i)
    doc['meshes'][0]['primitives'].append(p)
    np.save(out/(name+'_ids.npy'),ids)
    print(name,len(f),len(ids))
def finish(node):
    base=doc['meshes'][0]
    base['extras']=dict(openyamm_lods=[1,2,3])
    doc['meshes'].extend(dict(name=f'{node}_LOD{i}',primitives=[]) for i in [1,2,3])
    if node=='Mage':
        base['extras']['openyamm_shadow_lods']=[4,5,6,7]
        shadow=merge_shadow(doc,g.bin,base)
        k=shadow['primitives'][0]['attributes']['POSITION']
        xyz=g.accessor(k)
        doc['accessors'][k].update(min=xyz.min(0).tolist(),max=xyz.max(0).tolist())
        doc['meshes'].append(shadow)
        doc['meshes'].extend(dict(name=f'Mage_Shadow_LOD{i}',primitives=[]) for i in [1,2,3])
    doc['buffers'][0]['byteLength']=len(g.bin)
    g.write(out/f'{node}.glb')

assert np.allclose(data['v'],rig.m['v'],atol=1e-7)
for i,(stem,name) in enumerate([('pmn2','Mage_A'),('pmn2_head','MageHead')]):
    m=data['head']==i
    add_set(stem,name,data['v'],tri[m],data['normals'][m],data['uv'][m])
finish('Mage')
rv.apply_variants(out/'Mage.glb',out/'tiers.glb',out/'dyes.json')
d,buf=rv.read_glb(out/'tiers.glb')
p=d['meshes'][0]['primitives'][1]
p['extensions']={'KHR_materials_variants':dict(mappings=[dict(material=p['material'],variants=[0,1,2,3])])}
rv.write_glb(out/'Mage.glb',d,buf)

g.bin=bytearray()
doc.clear()
doc.update(asset=dict(version='2.0'),nodes=[dict(name='Staff',mesh=0)],scene=0,scenes=[dict(nodes=[0])],
           buffers=[dict(byteLength=0)],meshes=[dict(name='Staff',primitives=[])],
           images=[],textures=[],materials=[],bufferViews=[],accessors=[])
pole=np.load(work/'pole.npz')
atlas=np.load(work/'staff_uv.npz')
assert np.max(abs(pole['v'][pole['tri']]/1000-atlas['positions']))<1e-6
add_set('pmn2_staff','Ash',pole['v']/1000,pole['tri'],data['wood'],atlas['uv'],False)
finish('Staff')
