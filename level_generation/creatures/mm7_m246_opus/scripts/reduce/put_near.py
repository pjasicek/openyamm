"""put_near.py <lods.glb> <near.npz> <count> <level 0|1> <out.glb>: level 0 or 1 and its shadow mesh from the triangles of near.py. Every vertex is one of LOD0, bytes unchanged."""
import json, sys; from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import glb
src, npz, count, level, out = sys.argv[1:6]; d, B = glb.load(src); R = np.load(npz); N = json.loads((Path(__import__('os').environ.get('REDUCE_PROJECT', H.parents[1])) / 'work/reduce/config.json').read_text())['node']; M = {m['name']: m for m in d['meshes']}; base = M[N]; name = N if level == '0' else N + '_LOD1'
def put(parts):
    """parts: (LOD0 primitive, triangles) joined into one set of accessors."""
    at, off, F = {}, 0, []
    ks = list(parts[0][0]['attributes'])
    cols = {k: [] for k in ks}
    for p, T in parts:
        u, inv = np.unique(T, return_inverse=True); F.append(inv.reshape(T.shape) + off); off += len(u)
        for k in ks: cols[k].append(glb.acc(d, B, p['attributes'][k])[u])
    for k in ks: a = d['accessors'][parts[0][0]['attributes'][k]]; at[k] = glb.add(d, B, np.concatenate(cols[k]), a['componentType'], a['type'], k == 'POSITION'); [d['accessors'][at[k]].update(normalized=True) for _ in [0] if a.get('normalized')]
    F = np.concatenate(F); return at, glb.add(d, B, F.ravel()[:, None], 5123 if off < 65536 else 5125, 'SCALAR')
T = [R[f'{count}_{k}'] for k in range(len(base['primitives']))]; src0 = [dict(p, attributes=dict(p['attributes'])) for p in base['primitives']]
for p, q, t in zip(M[name]['primitives'], src0, T): p['attributes'], p['indices'] = put([(q, t)])
s = M[name + '_Shadow']['primitives']; assert len(s) == 1; s[0]['attributes'], s[0]['indices'] = put(list(zip(src0, T)))
print(name, {k: v for k, v in glb.counts(d).items()}); glb.save(out, d, B)
