"""same_shape.py old.glb new.glb: are meshes, UVs, skin, rig and clips byte for byte the same (only pictures and materials may differ)?"""
import hashlib, json, struct, sys
def load(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]; S = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def acc(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); assert 'byteStride' not in v; return hashlib.md5(B[o:o + a['count'] * S[a['componentType']] * K[a['type']]]).hexdigest()
    r = {}
    for m in d['meshes']:
        for j, p in enumerate(m['primitives']): r[f"{m['name']}[{j}]"] = {**{k: acc(i) for k, i in p['attributes'].items()}, 'indices': acc(p['indices'])}
    for a in d['animations']: r['clip ' + a['name']] = [(c['target'], acc(a['samplers'][c['sampler']]['input']), acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']]
    r['nodes'] = [{k: v for k, v in x.items() if k != 'extras'} for x in d['nodes']]; r['skin'] = [(s['joints'], acc(s['inverseBindMatrices'])) for s in d['skins']]; return r
a, b = load(sys.argv[1]), load(sys.argv[2]); bad = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
for k in bad: print('DIFFERS', k, [x for x in a[k] if a[k][x] != b[k].get(x)] if isinstance(a.get(k), dict) and isinstance(b.get(k), dict) else '')
print('compared', len(a), 'parts,', len(bad), 'differ')
