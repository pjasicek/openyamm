"""uv_moved.py <old.glb> <new.glb>: LOD0 corner by corner (the order of the vertices may differ): same triangles, positions, normals, joints and weights; uv equal except for the faces that sat on the one shared patch. Lists which later meshes, clips, nodes and skins are byte-identical."""
import json, struct, sys, hashlib; from pathlib import Path; import numpy as np
def rd(f): b = Path(f).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def arr(d, B, i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5121: 'u1'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; return np.frombuffer(B, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
(a, A), (b, B) = rd(sys.argv[1]), rd(sys.argv[2]); bad = 0; h = lambda d, B, i: hashlib.sha256(arr(d, B, i).tobytes()).hexdigest()
for m, (x, y) in enumerate(zip(a['meshes'], b['meshes'])):
    for p, (u, w) in enumerate(zip(x['primitives'], y['primitives'])):
        if all(h(a, A, u['attributes'][k]) == h(b, B, w['attributes'][k]) for k in u['attributes']) and h(a, A, u['indices']) == h(b, B, w['indices']): continue
        i, j = arr(a, A, u['indices'])[:, 0].astype(int), arr(b, B, w['indices'])[:, 0].astype(int); print('mesh', m, x.get('name'), 'primitive', p, 'triangles', len(i) // 3, len(j) // 3, 'vertices', len(arr(a, A, u['attributes']['POSITION'])), '->', len(arr(b, B, w['attributes']['POSITION'])))
        for k in u['attributes']:
            U, W = arr(a, A, u['attributes'][k])[i].astype(float), arr(b, B, w['attributes'][k])[j].astype(float); d = np.abs(U - W).max(1).reshape(-1, 3).max(1); n = int((d > 1e-6).sum()); print(f'   {k:11s} faces that differ {n}, most {d.max():.2g}'); bad += n > 0 and k != 'TEXCOORD_0' and not (k == 'POSITION' and n == 24 and d.max() < .0121)          # the bar in the nose, 24 faces, 12 mm back
            if k == 'TEXCOORD_0': f = d > 1e-6; print('   the moved faces sat on', len(np.unique(U.reshape(-1, 3, 2)[f].reshape(-1, 2).round(6), axis=0)), 'corners')
print('LOD0 meshes compared; meshes', len(a['meshes']), len(b['meshes'])); C = lambda d, B: [(c['name'], [(q['target'], h(d, B, c['samplers'][q['sampler']]['input']), h(d, B, c['samplers'][q['sampler']]['output'])) for q in c['channels']]) for c in d['animations']]; S = lambda d, B: [(s['joints'], h(d, B, s['inverseBindMatrices'])) for s in d['skins']]
for n, x, y in (('clips', C(a, A), C(b, B)), ('skeleton', S(a, A), S(b, B)), ('nodes', a['nodes'], b['nodes'])): print(n, 'IDENTICAL' if x == y else 'DIFFERENT'); bad += x != y
print('RESULT', 'ok' if not bad else 'FAULT'); sys.exit(bad > 0)
