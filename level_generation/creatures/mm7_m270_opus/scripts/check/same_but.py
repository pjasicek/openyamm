"""Two GLBs byte by byte: which accessors, images, nodes, materials differ. same_but.py old.glb new.glb (gltf_venv python)"""
import sys, json, hashlib, pygltflib
def load(f):
    g = pygltflib.GLTF2().load(f); b = g.binary_blob(); j = json.loads(g.to_json()); v = lambda i: hashlib.sha256(b[j['bufferViews'][i].get('byteOffset', 0) or 0:][:j['bufferViews'][i]['byteLength']]).hexdigest(); return j, v
(a, va), (b, vb) = map(load, sys.argv[1:3])
print('accessors', len(a['accessors']), len(b['accessors']), 'different', [i for i, (x, y) in enumerate(zip(a['accessors'], b['accessors'])) if va(x['bufferView']) != vb(y['bufferView']) or {k: x.get(k) for k in ('count', 'type', 'componentType', 'min', 'max')} != {k: y.get(k) for k in ('count', 'type', 'componentType', 'min', 'max')}])
for k in ('nodes', 'meshes', 'skins', 'animations', 'scenes'): print(k, 'identical' if a.get(k) == b.get(k) else 'DIFFERENT')
print('images different', [x['name'] for x, y in zip(a['images'], b['images']) if va(x['bufferView']) != vb(y['bufferView'])], 'of', len(a['images'])); print('materials different', [x['name'] for x, y in zip(a['materials'], b['materials']) if x != y])
for x, y in zip(a['materials'], b['materials']):
    if x != y: print(x['name'], 'keys that differ', [k for k in x if x[k] != y.get(k)], [k for k in x['extras'] if x['extras'][k] != y['extras'].get(k)])
