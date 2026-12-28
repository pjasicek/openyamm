"""Audit of the actor and the read-only, previous source."""
from copy import deepcopy
from hashlib import sha256
from glblib import Glb
from common import *
target=W/'before_b3/mm7_m470.glb'
triangles=[]
for path in [target,MODEL]:
    file=Glb(path)
    d=file.d
    triangles.append([sum(file.acc(p['indices']).size//3 for p in m['primitives']) for m in d['meshes']])
    print(path)
    print('joints',len(d['skins'][0]['joints']))
    print(d['extensions']['KHR_materials_variants']['variants'])
    print('clips',[(a['name'],round(float(file.end(a['name'])),4)) for a in d['animations']])
    for m in d['meshes']:
        p=m['primitives']
        print(m['name'],sum(len(file.acc(a['indices']))//3 for a in p),[d['materials'][a['material']]['name'] for a in p])
        if path==MODEL:
            assert sum(len(file.acc(a['indices'])) for a in p)%3==0
            for q in p:
                w=file.acc(q['attributes']['WEIGHTS_0'])
                assert w.shape[1]==4 and np.allclose(w.sum(1),1)
                if 'Shadow' in m['name'] or d['materials'][q['material']]['name']=='Body': continue
                materials=[deepcopy(d['materials'][k['material']]) for k in q['extensions']['KHR_materials_variants']['mappings']]
                assert len(materials)==3
                for mat in materials:
                    assert 'openyamm_region_ramps' in mat['extras']
                    mat.pop('name',None)
                    mat['extras'].pop('openyamm_region_ramps',None)
                assert materials[0]==materials[1]==materials[2]
    print('skin names', [s['name'] for s in d['skins']])

accepted=Glb(target)
previous=accepted.d
# PNG compression moves all following views. Ignore only physical offsets and
# the four replacement image lengths, comparing every other byte of view data.
changed={im['bufferView']:im['name'] for im in d['images']
         if im['name'] in ('Body_basecolor','Far1_basecolor','Far2_basecolor','Far3_basecolor')}
assert len(changed)==4
def contents(model,i):
    v=model.d['bufferViews'][i]
    start=v.get('byteOffset',0)
    return model.B[start:start+v['byteLength']]
def metadata(model):
    doc=deepcopy(model.d)
    doc['buffers'][0].pop('byteLength')
    for i,view in enumerate(doc['bufferViews']):
        view.pop('byteOffset',None)
        if i in changed:view.pop('byteLength')
    return doc
assert metadata(file)==metadata(accepted)
print('B2',sha256(target.read_bytes()).hexdigest())
print('B3',sha256(MODEL.read_bytes()).hexdigest())
for i in range(len(d['bufferViews'])):
    a,b=contents(accepted,i),contents(file,i)
    if i in changed:
        assert a!=b and b==(W/'maps'/(changed[i]+'.png')).read_bytes()
        print('Graded',changed[i],sha256(b).hexdigest())
    else:
        assert a==b,i
print('B2 to B3 metadata matches apart from buffer offsets and image sizes.')
print('All',len(d['accessors']),'accessors,',len(d['meshes']),'meshes including shadows,',
      len(d['animations']),'clips, rig, UVs, materials, variants and',len(d['images'])-4,'other images identical.')
print((OUT/'grade.txt').read_text().strip())
assert (target.parent/'actors_rows.patch').read_bytes()==(P/'ready/actors_rows.patch').read_bytes()
print('Actor patch identical to STOP B2.')
source=Glb(W/'uncoloured.glb')
assert previous['extensions']['KHR_materials_variants']==d['extensions']['KHR_materials_variants']
assert set(a['name'] for a in d['animations'])==set(a['name'] for a in previous['animations'])
for key in ('animations','nodes','skins'):
    assert d[key]==source.d[key]
for i in range(len(d['accessors'])):
    assert np.array_equal(file.acc(i),source.acc(i))
print('Same role and tier names as previous. Nodes, joints, animation, geometry and all',
      len(d['accessors']),'accessors unchanged by tier pass.')
cap=[12000,4000,1600,900,1200,1000,600,350]
assert len(triangles[1])==8 and np.all(A(triangles[1])<=cap)
with (OUT/'levels.tsv').open('w') as stream:
    print('Class','LOD','Ceiling','Previous','Final','Held',sep='\t',file=stream)
    for i,(limit,old,new) in enumerate(zip(cap,*triangles)):
        print('Body' if i<4 else 'Shadow',i%4,limit,old,new,0,sep='\t',file=stream)
assert (P/'ready/mm7_m470.glb').read_bytes()==MODEL.read_bytes()==(W/'cand/source/worlds/mm7/models/mm7_m470.glb').read_bytes()
print('Reviewed export, source of the private game cook and ready GLB identical.')
