"""Transplant the accepted eight clips into the installed source layout, then audit the serialized result."""
from inputs import *
from hashlib import sha256
import struct
from copy import deepcopy

folder=root/'assets_source/worlds/mm6/models'
src=folder/'mm6_pmn2.glb'
dest=P/'export/mm6_pmn2_astra.glb'
staff=P/'export/mm6_pmn2_staff_astra.glb'
assert staff.read_bytes()==(folder/'mm6_pmn2_staff.glb').read_bytes()
original=Glb(src)
approved=Glb(P/'review/s6a/preview.glb')
revised=deepcopy(original)
doc=original.json
assert doc['animations']==approved.json['animations']
assert doc['skins']==approved.json['skins']
nodes=deepcopy(approved.json['nodes'])
assert nodes[[n['name'] for n in nodes].index('Staff')].pop('mesh')==1
assert doc['nodes']==nodes
assert np.array_equal(original.accessor(doc['skins'][0]['inverseBindMatrices']),
                      approved.accessor(approved.json['skins'][0]['inverseBindMatrices']))
for a,b in zip(doc['meshes'][0]['primitives'],approved.json['meshes'][0]['primitives'],strict=True):
    for k in ('POSITION','JOINTS_0','WEIGHTS_0'):
        assert np.array_equal(original.accessor(a['attributes'][k]),approved.accessor(b['attributes'][k]))


from pivots6b import curves,pivot
from motion import neck,head,C
model=Model(approved)
assert [doc['nodes'][i]['name'] for i in [neck,head]]==['mixamorig:Neck','mixamorig:Head']
assert model.parent[head]==neck and doc['nodes'][neck]['children']==[head]
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        attrs=prim['attributes']
        assert not original.accessor(attrs['WEIGHTS_0'])[original.accessor(attrs['JOINTS_0'])==model.joints.index(neck)].any()
adjusted={}
peaks={}
for role in curves:
    clip=doc['animations'][model.clips[role]]
    times=model.clip_times(role)
    world=np.array([model.world(model.sample(role,t)) for t in times])
    offsets=np.array([pivot(role,k) for k in range(len(times))])
    assert not offsets[[0,-1]].any()
    peaks[role]=float(np.linalg.norm(offsets,axis=1).max())
    delta=offsets@C/1000
    for channel in clip['channels']:
        node=channel['target']['node']
        if node not in (neck,head) or channel['target']['path']!='translation':continue
        sampler=clip['samplers'][channel['sampler']]
        assert np.array_equal(approved.accessor(sampler['input'])[:,0],times)
        i=sampler['output']
        # Only the unweighted pivot moves. Cancel its translation in the weighted child's local space.
        local=np.linalg.solve(world[:,model.parent[node],:3,:3],delta[...,None])[...,0]
        adjusted[i]=(approved.accessor(i)+local*(1 if node==neck else -1)).astype('<f4')
assert len(adjusted)==2*len(curves)
def output(i):
    return adjusted[i] if i in adjusted else approved.accessor(i)

replace={'Walking','Jog','Running','Attack','Cast','Hit','Death','Dead'}
outputs={}
selected=np.zeros(len(original.bin),dtype=bool)
for clip in doc['animations']:
    for sampler in clip['samplers']:
        idx=sampler['output']
        assert np.array_equal(original.accessor(sampler['input']),approved.accessor(sampler['input']))
        if clip['name'] not in replace:
            assert np.array_equal(original.accessor(idx),approved.accessor(idx))
            continue
        acc=revised.json['accessors'][idx]
        view=doc['bufferViews'][acc['bufferView']]
        off=view.get('byteOffset',0)
        end=off+view['byteLength']
        raw=output(idx)
        assert not acc.get('byteOffset') and not view.get('byteStride') and acc['componentType']==5126
        assert np.isfinite(raw).all() and raw.nbytes==end-off and not selected[off:end].any()
        selected[off:end]=True
        revised.bin[off:end]=raw.astype('<f4').tobytes()
        acc.update(min=raw.min(0).tolist(),max=raw.max(0).tolist())
        outputs[idx]=clip['name']
assert set(outputs.values())==replace and len(outputs)==8*202

# Stage a complete GLB locally. Re-read it before replacing the project export.
scratch=P/'work/s6b'/dest.name
revised.write(scratch)
saved=Glb(scratch)
def raw_json(path):
    b=path.read_bytes()
    size=struct.unpack_from('<I',b,12)[0]
    return b[20:20+size].rstrip()
def encode(j):return json.dumps(j,separators=(',',':')).encode()
assert raw_json(scratch)==encode(saved.json)
restored=deepcopy(saved.json)
for idx in outputs:
    for key in ('min','max'):
        restored['accessors'][idx][key]=doc['accessors'][idx][key]
    assert np.array_equal(saved.accessor(idx),output(idx))
assert raw_json(src)==encode(restored)
def digest(b):return sha256(b).hexdigest()
def protected(g):return np.frombuffer(g.bin,'u1')[~selected].tobytes()
assert protected(original)==protected(saved)
def view_bytes(g,i):
    v=g.json['bufferViews'][i]
    k=v.get('byteOffset',0)
    assert not selected[k:k+v['byteLength']].any()
    return g.bin[k:k+v['byteLength']]
def static(g):
    j=g.json
    def hashed(ids):
        return digest(b''.join(view_bytes(g,j['accessors'][i]['bufferView']) for i in sorted(ids)))
    mesh={}
    for m in j['meshes']:
        ids=set()
        for p in m['primitives']:
            ids.update([p['indices'],*p['attributes'].values()])
        mesh[m['name']]=hashed(ids)
    assert len(mesh)==8
    return dict(meshes=mesh,bind=hashed([j['skins'][0]['inverseBindMatrices']]),
                images={im['name']:digest(view_bytes(g,im['bufferView'])) for im in j['images']},
                materials=digest(encode(j['materials'])),nodes=digest(encode(j['nodes'])))
evidence=static(saved)
assert evidence==static(original)
for i in range(len(doc['accessors'])):
    if i not in outputs:
        assert view_bytes(original,doc['accessors'][i]['bufferView'])==view_bytes(saved,doc['accessors'][i]['bufferView'])
result=dict(source=digest(src.read_bytes()),export=digest(scratch.read_bytes()),staff_both=digest(staff.read_bytes()),
            clips=sorted(replace),look_pivot_peak_mm=peaks,output_accessors=len(outputs),protected_accessors=len(doc['accessors'])-len(outputs),
            protected_bin_bytes=len(protected(saved)),protected_bin_sha256_both=digest(protected(saved)),
            protected_bin_differences=0,json_after_restoring_output_bounds_sha256_both=digest(raw_json(src)),
            static_sha256_both=evidence)
scratch.replace(dest)
(P/'review/s6b/parity.json').write_text(json.dumps(result,indent=2)+'\n')
print(result['export'],result['protected_bin_bytes'],'protected bytes',len(evidence['images']),'images')
