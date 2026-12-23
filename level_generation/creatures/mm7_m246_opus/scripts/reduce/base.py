"""base.py <far.glb> <installed.glb> <out.glb> [levels, e.g. 3]: only these levels (default 1, 2, 3); <installed.glb> may be the result of an earlier call. Else: the installed file with only the far colour and shadow meshes (and their materials and pictures) of <far.glb>: LOD0, skin, nodes and clips stay those of the installed file.
Refuses when nodes, joints or LOD0 of the two files differ. Prints what the old far file had different."""
import copy, json, sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb
f, F = glb.load(sys.argv[1]); d, B = glb.load(sys.argv[2]); same = lambda a, b: json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True); body = d['meshes'][0]; N = body['name']; LV = sys.argv[4] if len(sys.argv) > 4 else '123'
raw = lambda x, X, i: glb.acc(x, X, i).tobytes(); sig = lambda x, X, m: [[*(raw(x, X, p['attributes'][k]) for k in sorted(p['attributes'])), raw(x, X, p['indices'])] for p in m['primitives']]
assert [n.get('name') for n in d['nodes']] == [n.get('name') for n in f['nodes']] and same(d['nodes'], f['nodes']), 'nodes differ'
assert [k['joints'] for k in d['skins']] == [k['joints'] for k in f['skins']] and all(raw(d, B, a['inverseBindMatrices']) == raw(f, F, b['inverseBindMatrices']) for a, b in zip(d['skins'], f['skins'])), 'skins differ'
assert sig(d, B, body) == sig(f, F, f['meshes'][0]), 'LOD0 differs'
clip = lambda x, X, a: [(raw(x, X, s['input']), raw(x, X, s['output'])) for s in a['samplers']]; print('clips that differ (the installed ones are kept):', [a['name'] for a, b in zip(d['animations'], f['animations']) if a['name'] != b['name'] or clip(d, B, a) != clip(f, F, b)])
assert [m['name'] for m in d['materials']] == [m['name'] for m in f['materials']]; img = lambda x, X, i: bytes(X[(v := x['bufferViews'][x['images'][i]['bufferView']]).get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
f0 = [i for i in range(len(f['images'])) if i >= len(d['images']) or img(d, B, i) != img(f, F, i)]; print('pictures that differ', [f['images'][i].get('name') for i in f0]); lo = {i for i in f0 if '_lod' in f['images'][i].get('name', '').lower() or 'far' in f['images'][i].get('name', '').lower()}; print('of them not from a far level:', [f['images'][i].get('name') for i in f0 if i not in lo])
assert same(d.get('textures'), f.get('textures')) and len(d['images']) == len(f['images']); bad = [m['name'] for m, n in zip(d['materials'], f['materials']) if not same(m, n)]; print('materials that differ', bad)
import re
for i in lo:
    if not any(f'{w}{l}' in f['images'][i]['name'].lower() for w in ('lod', 'far') for l in LV): continue
    x = img(f, F, i); B.extend(b'\0' * (-len(B) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(x))); B.extend(x); d['images'][i] = dict(f['images'][i], bufferView=len(d['bufferViews']) - 1)
for k, n in enumerate(f['materials']):
    if d['materials'][k]['name'] in bad and re.search(f'(LOD|Far)[{LV}]', n['name']): d['materials'][k] = copy.deepcopy(n)
M = {m['name']: m for m in d['meshes']}
for m in f['meshes']:
    if not any(m['name'].startswith(f'{N}_LOD{l}') for l in LV): continue
    q = copy.deepcopy(m['primitives'])
    for p in q: p['attributes'] = {k: glb.add(d, B, glb.acc(f, F, i), f['accessors'][i]['componentType'], f['accessors'][i]['type'], k == 'POSITION') for k, i in p['attributes'].items()}; p['indices'] = glb.add(d, B, glb.acc(f, F, p['indices']).reshape(-1, 1), f['accessors'][p['indices']]['componentType'], 'SCALAR')
    for p, r in zip(q, m['primitives']):
        for k, i in r['attributes'].items():
            if f['accessors'][i].get('normalized'): d['accessors'][p['attributes'][k]]['normalized'] = True
    M[m['name']]['primitives'] = q
glb.save(sys.argv[3], d, B); print(glb.counts(d))
