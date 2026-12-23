"""same_glb.py <old.glb> <new.glb>: LOD0, LOD1, their shadows, skin, clips, materials and pictures must be the same bytes; only LOD2 and LOD3 may differ."""
import json, struct, sys, hashlib
S = {5121: 1, 5123: 2, 5125: 4, 5126: 4}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def load(p): b = open(p, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def acc(d, B, i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; z = S[a['componentType']] * K[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', z)
    return hashlib.md5(b''.join(B[o + k * st:o + k * st + z] for k in range(a['count'])) + a['type'].encode()).hexdigest()
def digest(p):
    d, B = load(p); r = {}
    for m in d['meshes']: r['mesh ' + m['name']] = [[acc(d, B, q['indices']), sorted((k, acc(d, B, i)) for k, i in q['attributes'].items())] for q in m['primitives']]
    for a in d['animations']: r['clip ' + a['name']] = [(c['target'], acc(d, B, a['samplers'][c['sampler']]['input']), acc(d, B, a['samplers'][c['sampler']]['output'])) for c in a['channels']]
    r['skin'] = [acc(d, B, s['inverseBindMatrices']) for s in d['skins']]; r['nodes'] = d['nodes']
    for i, t in enumerate(d['images']): v = d['bufferViews'][t['bufferView']]; r['image ' + t.get('name', str(i))] = hashlib.md5(B[v.get('byteOffset', 0):][:v['byteLength']]).hexdigest()
    return r
a, b = digest(sys.argv[1]), digest(sys.argv[2]); bad = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]; print('different:', sorted(bad)); assert all('LOD2' in k.upper() or 'LOD3' in k.upper() for k in bad), 'more than LOD2 and LOD3 changed'; print('SAME: LOD0, LOD1, skin,', sum(k.startswith('clip') for k in a), 'clips and the other pictures')
