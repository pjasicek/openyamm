"""Pack the LOD1 body and filter LOD1-only relief, retaining the original GLB slots."""
from trim1 import *
import balance4 as b
import json,io
from PIL import Image
from relief_trim1 import toes,filter_map

b.src=w/'bake'
b.dest=w/'balanced'
b.dest.mkdir(exist_ok=True)
b.doc,b.buf=read_glb(w/'reduced.glb')
b.balance(0,'body',(1,))
(w/'means.json').write_text(json.dumps(b.record,indent=2))
assert max(x['worst_1'] for x in b.record.values())<3
rebuilt=b.doc
buf=bytearray(b.buf)
mesh=rebuilt['meshes'][1]
p=mesh['primitives'][0]
def vectors(p,k):
    return floats(rebuilt,buf,p['attributes'][k])
original=source_faces(rebuilt,buf,p)
repaired=toes(vectors(p,'POSITION'),vectors(p,'NORMAL'),original)
p=mesh['primitives'][0]=subset_primitive(rebuilt,buf,p,repaired,[])
shadow=merge_body_shadow(rebuilt,buf,mesh)
tuck_shadow(rebuilt,buf,shadow,rebuilt['meshes'][0],1)
updates={}

def replace(index,data,count):
    a=doc['accessors'][index]
    updates[a['bufferView']]=data
    a['count']=int(count)
    if a['type']=='VEC3' and 'min' in a:
        points=np.frombuffer(data,'<f4').reshape(-1,3)
        a.update(min=points.min(0).tolist(),max=points.max(0).tolist())

# Keep all skin and normal splits. Split again at the boundaries of the new UV charts.
f=source_faces(rebuilt,buf,p)
uv=np.load(w/'bake/lod1.npz')['p0_uv'].astype('<f4')
keys,idx=np.unique(np.column_stack((f.ravel(),uv.reshape(-1,2))),axis=0,return_inverse=True)
refs=keys[:,0].astype(int)
target=near['primitives'][0]
for k,index in target['attributes'].items():
    values=keys[:,1:].astype('<f4') if k=='TEXCOORD_0' else rows(rebuilt,buf,p['attributes'][k])[refs]
    replace(index,values.tobytes(),len(keys))
assert len(keys)<65536 and doc['accessors'][target['indices']]['componentType']==5123
replace(target['indices'],idx.astype('<u2').tobytes(),idx.size)
def slots(pr):
    return dict(pr['attributes'],indices=pr['indices'])
shadow_slots=slots(shadow['primitives'][0])
for k,index in slots(doc['meshes'][5]['primitives'][0]).items():
    i=shadow_slots[k]
    assert doc['accessors'][index]['componentType']==rebuilt['accessors'][i]['componentType']
    replace(index,accessor_bytes(rebuilt,buf,i),rebuilt['accessors'][i]['count'])
for kind,t in material_maps(doc['materials'][target['material']]).items():
    image=doc['images'][doc['textures'][t]['source']]
    assert image['name']=='Townsman_AA_lod1_'+kind
    updates[image['bufferView']]=(b.dest/f'lod1_p0_{kind}.png').read_bytes()

for i,primitive in enumerate(mesh['primitives']):
    t=material_maps(doc['materials'][primitive['material']])['normal']
    image=doc['images'][doc['textures'][t]['source']]
    assert image['name'].endswith('_lod1_normal')
    slot=image['bufferView']
    view=doc['bufferViews'][slot]
    off=view.get('byteOffset',0)
    data=updates[slot] if i==0 else raw[off:off+view['byteLength']]
    normals=np.asarray(Image.open(io.BytesIO(data)))
    faces=source_faces(rebuilt,buf,primitive)
    atlas=uv if i==0 else vectors(primitive,'TEXCOORD_0')[faces]
    normals=filter_map(i,normals,vectors(primitive,'POSITION')[faces],atlas)
    stream=io.BytesIO()
    Image.fromarray(normals).save(stream,'PNG')
    updates[slot]=stream.getvalue()

assert len(updates)==17
packed=bytearray()
for i,view in enumerate(doc['bufferViews']):
    start=view.get('byteOffset',0)
    data=updates.get(i,raw[start:start+view['byteLength']])
    packed.extend(b'\0'*(-len(packed)%4))
    view.update(byteOffset=len(packed),byteLength=len(data))
    packed.extend(data)
write_glb(w/'trim.glb',doc,bytes(packed))
print('Body vertices',len(keys),'candidate bytes',(w/'trim.glb').stat().st_size)
