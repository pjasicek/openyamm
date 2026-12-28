"""Verify the exact GLBs, source images, tier mapping, frozen geometry, private bindings and tour evidence."""
import hashlib,json,struct,os
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=P/'review'/os.environ.get('M438_REVIEW','stopB2')
live=P.parents[2]/'assets_dev/worlds/mm7/models/actors.yml'
for file in ('mm7_m438','mm7_m438_forearm_astra'):
    actor=file=='mm7_m438'
    path=P/'ready'/(file+'.glb')
    raw=path.read_bytes()
    assert raw==(P/'export'/path.name).read_bytes()==(W/'cand/source/worlds/mm7/models'/path.name).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
    for im in doc['images']:
        v=doc['bufferViews'][im['bufferView']]
        k=28+n+v.get('byteOffset',0)
        assert raw[k:k+v['byteLength']]==(P/'textures'/(im['name']+'.png')).read_bytes()
    print(path.name,len(raw),hashlib.sha256(raw).hexdigest(),len(doc['images']),'images identical')
    extra=doc['meshes'][0]['extras']
    assert extra['openyamm_lods']==[1,2,3]
    if actor:
        assert extra['openyamm_shadow_lods']==[4,5,6,7]
        ext='KHR_materials_variants'
        assert [x['name'] for x in doc['extensions'][ext]['variants']]==['m438_a','m438_b','m438_c']
        for mesh in doc['meshes'][:4]:
            for prim in mesh['primitives']:
                mats=[doc['materials'][u['material']] for u in prim['extensions'][ext]['mappings']]
                assert len(mats)==3
                assert len(set(m['extras']['openyamm_region_mask']['index'] for m in mats))==1
                assert all(len(m['extras']['openyamm_region_ramps'][0]['colors'])==16 for m in mats)
    for mesh in doc['meshes']:
        print(mesh['name'],sum(doc['accessors'][prim['indices']]['count']//3 for prim in mesh['primitives']))
for name in ['Head','Body','Arm']:
    x=np.load(W/'frozen'/(name+'.npz'))
    uv=x['uv'];area=abs(np.linalg.det(uv[:,1:]-uv[:,:1]))*.5
    assert (area>0).all()
    print(name,'UV area sum',round(100*float(area.sum()),5),'min',area.min())
before=live.read_text();after=(W/'cand/cooked/worlds/mm7/models/actors.yml').read_text()
assert after.count('mm7_m438_forearm_astra.glb')==3
assert after.count('impact: 0.600')==before.count('impact: 0.600')+6
assert before.count('mm7_m438_forearm_astra.glb')==0
patch=(P/'ready/actors_rows.patch').read_text().splitlines()
assert len([x for x in patch if x.startswith('+ ')])==9
counts={'fight':36,'look':4}
tours=['day','dungeon']
if D.name=='stopB2':tours+=['dungeon_before','look','reference','lod0','lod1','lod2','lod3','fight']
for key in tours:
    root=D/'game'/key
    shots=list(root.glob('*.png'))
    assert (root/'tour.yml').stat().st_mtime_ns>max(f.stat().st_mtime_ns for f in (P/'ready').glob('*.glb'))
    assert 'Run record:' in (root/'render.log').read_text()
    assert len(shots)==counts.get(key,3)
    assert min(f.stat().st_mtime_ns for f in shots)>(root/'tour.yml').stat().st_mtime_ns
    if key.startswith('lod'):assert 'lod='+key[-1]+' ' in (root/'game.log').read_text(errors='replace')
    print(key,len(shots))

with Image.open(D/'head.jpg') as faces:
    assert faces.size==(2020,3*436), 'Expected the three tiers at 1 m and 3 m'
    faces.verify()
print('Three portrait rows present')
