"""levels.py <installed.glb> <new.glb>: per mesh, whether every accessor, material and picture it uses is byte for byte the same; plus skins, clips and nodes."""
import json, struct, sys, hashlib
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def raw(j, d, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[a['componentType']] * {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', w); return (a['componentType'], a['count'], b''.join(d[o + k * s:o + k * s + w] for k in range(a['count'])))
def pic(j, d, t):
    im = j['images'][j['textures'][t].get('source', 0) if 'source' in j['textures'][t] else next(iter(j['textures'][t]['extensions'].values()))['source']]; v = j['bufferViews'][im['bufferView']]; return hashlib.sha256(d[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]).hexdigest()
def res(j, d, x):
    if isinstance(x, dict): return {k: (pic(j, d, v) if k == 'index' else res(j, d, v)) for k, v in x.items()}
    return [res(j, d, y) for y in x] if isinstance(x, list) else x
def mesh(j, d, m):
    out = {}
    for i, p in enumerate(m['primitives']):
        for k, a in {**p['attributes'], 'indices': p['indices']}.items(): out[f'{i}.{k}'] = raw(j, d, a)
        ms = [p['material']] + [x['material'] for x in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])]; out[f'{i}.material'] = [res(j, d, j['materials'][x]) for x in ms]
    return out
(a, da), (b, db) = map(load, sys.argv[1:3]); B = {m['name']: m for m in b['meshes']}
for m in a['meshes']:
    x, y = mesh(a, da, m), mesh(b, db, B[m['name']]); t = lambda j, q: sum(j['accessors'][p['indices']]['count'] // 3 for p in q['primitives']); diff = [k for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)]
    print(f"{m['name']:34} {t(a, m):6} {t(b, B[m['name']]):6}", 'same' if not diff else 'DIFFERENT ' + ' '.join(diff)[:150])
an = lambda j, d: [(c.get('name'), [(ch['target'], raw(j, d, c['samplers'][ch['sampler']]['input']), raw(j, d, c['samplers'][ch['sampler']]['output'])) for ch in c['channels']]) for c in j.get('animations', [])]
sk = lambda j, d: [(s['joints'], raw(j, d, s['inverseBindMatrices'])) for s in j.get('skins', [])]
print('nodes', a['nodes'] == b['nodes'], 'skins', sk(a, da) == sk(b, db), 'clips', an(a, da) == an(b, db), 'variants', a.get('extensions') == b.get('extensions'))
