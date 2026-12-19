"""Build the two LOD0 meshes from the validated skin and frozen triangle corners."""
from daylight import *
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from splice_lods import compact,append_accessor,write_glb
from build_actor_lods import merge_shadow
cfg=json.loads((tex/'sor1_ramps.json').read_text())
def build(pole):
    glb=Glb(W/'check.glb')
    name='B_Staff' if pole else 'Sorcerer'
    if pole:
        glb.json=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],
                      buffers=[{}],bufferViews=[],accessors=[])
        glb.bin=bytearray()
    doc=glb.json
    base=dict(name=name,extras=dict(openyamm_lods=[1,2,3]),primitives=[])
    doc.update(meshes=[base],images=[],textures=[],materials=[],extensionsUsed=[ext],
               extensions={ext:dict(variants=[dict(name=v) for v in cfg['variants']])})
    def integer(data,kind):
        assert data.min()>=0 and data.max()<65536
        return append_accessor(doc,glb.bin,dict(count=len(data),type=kind,componentType=5123),data.astype('<u2').tobytes())
    for entry in cfg['materials']:
        part=entry['name']
        if (part=='staff')!=pole:continue
        atlas=np.load(work/f'{part}_uv.npz')
        uv=atlas['uv']*[1,-1]+[0,1]
        f=pfaces if pole else tri[atlas['which']]
        N=atlas['normals'] if pole else corner[atlas['which']]
        key=np.column_stack([f.ravel(),N.reshape(-1,3),uv.reshape(-1,2)]).astype('f')
        data,indices=np.unique(key,axis=0,return_inverse=True)
        ids=data[:,0].astype(int)
        pos=(wood if pole else V)[ids]@C*.001
        acc=glb.append_accessor
        attrs=dict(POSITION=acc(pos,'VEC3'),NORMAL=acc(data[:,1:4]@C,'VEC3'),TEXCOORD_0=acc(data[:,4:],'VEC2'))
        if not pole:attrs.update(JOINTS_0=integer(joints[ids],'VEC4'),WEIGHTS_0=acc(weight[ids],'VEC4'))
        def embed(kind):
            path=tex/f'sor1_{part}_{kind}.png'
            blob=path.read_bytes()
            glb.bin.extend(bytes(-len(glb.bin)%4))
            k=len(doc['images'])
            doc['images'].append(dict(name=path.stem,mimeType='image/png',bufferView=len(doc['bufferViews'])))
            doc['bufferViews'].append(dict(buffer=0,byteOffset=len(glb.bin),byteLength=len(blob)))
            doc['textures'].append(dict(source=k))
            glb.bin.extend(blob)
            return dict(index=k)
        pbr=dict(baseColorTexture=embed('basecolor'),metallicRoughnessTexture=embed('orm'),metallicFactor=0,roughnessFactor=1)
        normal=embed('normal')
        mask=embed('region_mask')
        maps=[]
        for i,t in enumerate(cfg['variants']):
            maps.append(dict(material=len(doc['materials']),variants=[i]))
            doc['materials'].append(dict(name=t+'_'+part,pbrMetallicRoughness=pbr,normalTexture=normal,
                  extras=dict(openyamm_specular_mask=True,openyamm_specular=1.,
                              openyamm_region_mask=mask,openyamm_region_ramps=entry['ramps'][t])))
        base['primitives'].append(dict(attributes=attrs,indices=integer(indices.ravel(),'SCALAR'),
                                       material=maps[0]['material'],extensions={ext:dict(mappings=maps)}))
    for k in range(1,4):doc['meshes'].append(dict(name=name+f'_LOD{k}',primitives=[]))
    if not pole:
        base['extras']['openyamm_shadow_lods']=[4,5,6,7]
        cast=merge_shadow(doc,glb.bin,base)
        cast['primitives'][0]['extensions']=base['primitives'][0]['extensions']
        doc['meshes'].append(cast)
        for k in range(1,4):doc['meshes'].append(dict(name=name+f'_Shadow_LOD{k}',primitives=[]))
    packed=compact(doc,glb.bin)
    write_glb(work/(name+'.glb'),doc,bytes(packed))
if __name__=='__main__':
    build(False)
    build(True)
