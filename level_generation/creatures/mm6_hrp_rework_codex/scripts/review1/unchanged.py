"""Require a pure map change, including all far vertex attributes and every native animation sampler."""
import hashlib
import json
import struct
from pathlib import Path
p=Path(__file__).resolve().parents[2]
def normalize(file):
    raw=file.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
    binary=memoryview(raw)[28+n:];views=doc.pop('bufferViews')
    def data(i):
        v=views[i];a=v.get('byteOffset',0)
        return hashlib.sha256(binary[a:a+v['byteLength']]).hexdigest()
    for acc in doc['accessors']:acc['bufferView']=data(acc['bufferView'])
    pictures=[data(im.pop('bufferView')) for im in doc['images']]
    doc.pop('buffers')
    return doc,pictures
a,pa=normalize(p/'work/review1/signed.glb');b,pb=normalize(p/'export/mm6_hrp.glb')
assert a==b
changed=[i for i in range(len(pa)) if pa[i]!=pb[i]]
assert changed
near=set()
for mesh in a['meshes'][:2]:
    for pr in mesh['primitives']:
        mids={pr['material'],*(m['material'] for m in pr['extensions']['KHR_materials_variants']['mappings'])} if 'extensions' in pr else {pr['material']}
        for mid in mids:
            def walk(obj):
                if isinstance(obj,dict):
                    if 'index' in obj:near.add(a['textures'][obj['index']]['source'])
                    for v in obj.values():walk(v)
                if isinstance(obj,list):
                    for v in obj:walk(v)
            walk(a['materials'][mid])
assert not near.intersection(changed)
out=dict(accessors_byte_identical=len(a['accessors']),mesh_count=len(a['meshes']),clips=[c['name'] for c in a['animations']],
         skin_joints=len(a['skins'][0]['joints']),identical_materials=len(a['materials']),near_images=sorted(near),
         changed_far_maps=[dict(index=i,name=a['images'][i].get('name'),old=pa[i],current=pb[i]) for i in changed])
(p/'review/review1/map-only.json').write_text(json.dumps(out,indent=2))
