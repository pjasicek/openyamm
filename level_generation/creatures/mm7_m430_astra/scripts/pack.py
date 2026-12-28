"""Preserve the exact clay channels and topology. Split vertices only at frozen UV seams."""
import export as out
from pose import body,knife,P
from retouch import revised
import numpy as np,json,struct
from copy import deepcopy
W=P/'work'
ready=P/'ready'
ready.mkdir(exist_ok=True)
ramps=json.loads((W/'ramps.json').read_text())
ext='KHR_materials_variants'
def pack(g,file):
    actor=g==body
    doc=out.doc=deepcopy(g.j)
    cut=doc['meshes'][0]['primitives'][0]['attributes']['POSITION']
    start=doc['accessors'][cut]['bufferView']
    data=out.blob=bytearray(g.b[:doc['bufferViews'][start].get('byteOffset',0)])
    del doc['accessors'][cut:]
    del doc['bufferViews'][start:]
    doc.update(images=[],textures=[],materials=[])
    doc['asset']['generator']='OpenYAMM Wight S4'
    if actor:
        doc.update(extensionsUsed=[ext],extensions={ext:dict(variants=[dict(name='m430_'+k) for k in 'abc'])})
    def tex(key):
        raw=(P/'textures'/(key+'.png')).read_bytes()
        data.extend(bytes(-len(data)%4))
        doc['images'].append(dict(name=key,mimeType='image/png',bufferView=len(doc['bufferViews'])))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(raw)))
        data.extend(raw)
        i=len(doc['textures']);doc['textures'].append(dict(source=i))
        return dict(index=i)
    def material(name,level):
        start=len(doc['materials'])
        if level>3:
            doc['materials'].append(dict(name=name))
            return start
        pbr=dict(baseColorTexture=tex(name+'_BaseColor'),metallicFactor=0,roughnessFactor=.96 if actor else .62)
        extras=dict(openyamm_specular=.06 if actor else .44)
        content=dict(pbrMetallicRoughness=pbr)
        if not level:
            pbr.update(metallicRoughnessTexture=tex(name+'_ORM'),roughnessFactor=1)
            content.update(normalTexture=tex(name+'_Normal'))
            extras.update(openyamm_specular=1,openyamm_specular_mask=True)
        if actor:
            mask=tex(name+'_Mask')
            for tier,ramp in zip('abc',ramps):
                meta=dict(**extras,openyamm_region_mask=mask,openyamm_region_ramps=[ramp])
                doc['materials'].append(dict(name=name+'_'+tier,extras=meta,**content))
        else:doc['materials'].append(dict(name=name,extras=extras,**content))
        return start
    for level,surf in enumerate(doc['meshes']):
        parts=surf['primitives']
        corners=[g.acc(t['indices']).reshape(-1,3).astype('i') for t in parts]
        attrs={k:np.vstack([g.acc(t['attributes'][k])[f].reshape(-1,g.acc(t['attributes'][k]).shape[1]) for t,f in zip(parts,corners)]) for k in parts[0]['attributes']}
        surf['primitives']=[]
        if level<4:
            keys=(['Head','Body'] if actor else ['Arm']) if not level else [('Body' if actor else 'Arm')+str(level)]
            off=0 if actor else sum(body.j['accessors'][p['indices']]['count']//3 for p in body.j['meshes'][level]['primitives'])
        else:keys=[surf['name']]
        seen=[]
        for name in keys:
            if level<4:
                m=np.load(W/'frozen'/(name+'.npz'))
                fid=m['fid']-off
                ids=(fid[:,None]*3+np.arange(3)).ravel()
                attr={k:v[ids] for k,v in attrs.items()}
                attr['TEXCOORD_0']=m['uv'].reshape(-1,2)
                seen.extend(ids)
            else:
                attr=attrs;seen=list(range(len(attrs['POSITION'])))
            rows,ix=np.unique(np.column_stack(list(attr.values())),axis=0,return_index=True,return_inverse=True)[1:]
            if actor and level<2:
                s=np.load(W/f'surface{level}.npz')
                attr['POSITION']=revised(level,s)[s['f'][fid]].reshape(-1,3)@out.C.T
            assert len(rows)<65536
            at={k:out.acc(v[rows],f'VEC{v.shape[1]}','u1' if k=='JOINTS_0' else 'f4',k=='POSITION') for k,v in attr.items()}
            mat=material(name,level)
            prim=dict(attributes=at,material=mat,indices=out.acc(ix.ravel(),'SCALAR','u2'))
            if actor and level<=3:prim['extensions']={ext:dict(mappings=[dict(material=mat+i,variants=[i]) for i in range(3)])}
            surf['primitives'].append(prim)
        assert np.array_equal(np.sort(seen),np.arange(len(attrs['POSITION'])))
    data.extend(bytes(-len(data)%4));doc['buffers']=[dict(byteLength=len(data))]
    s=json.dumps(doc,separators=(',',':'),allow_nan=False).encode();s+=b' '*(-len(s)%4)
    (ready/file).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(data),len(s),b'JSON')+s+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(file,len(data))
if __name__=='__main__':
    pack(body,'mm7_m430.glb')
    pack(knife,'mm7_m430_dagger_astra.glb')
