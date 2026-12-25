"""skin.py: posed vertices of a GLB. pose(doc, B, clip, second) -> joint matrices; posed(mesh) -> list per primitive of (positions, normals, uv, faces, material). As a program:
skin.py <glb with P_ clips> <out.json> <scale> : bounding-box diameter and middle height of LOD0 in every P_ clip, in game units (what the game's LOD choice sees)."""
import json, struct, sys, numpy as np
T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def load(f): b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def acc(d, B, i): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; return np.ndarray((q['count'], k), t, B, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def pose(d, B, clip, t):
    par = {c: i for i, x in enumerate(d['nodes']) for c in x.get('children', [])}; sk = d['skins'][0]; IB = acc(d, B, sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); L = {i: [np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float)] for i, x in enumerate(d['nodes'])}; an = next(a for a in d['animations'] if a['name'] == clip); seen = {}
    for c in an['channels']:
        s = an['samplers'][c['sampler']]; ti = seen.setdefault(s['input'], None); ti = seen[s['input']] = acc(d, B, s['input'])[:, 0] if ti is None else ti; v = acc(d, B, s['output']); p = c['target']['path']
        if p in ('translation', 'rotation'): L[c['target']['node']][p == 'rotation'] = v[min(np.searchsorted(ti, t - 1e-4), len(ti) - 1)].astype(float)
    M = {}
    def w(i):
        if i not in M: m = np.eye(4); m[:3, :3] = qm(L[i][1]); m[:3, 3] = L[i][0]; M[i] = w(par[i]) @ m if i in par else m
        return M[i]
    return np.array([w(j) for j in sk['joints']]) @ IB
def posed(d, B, mesh, Q):
    out = []
    for p in mesh['primitives']:
        a = p['attributes']; X = acc(d, B, a['POSITION']).astype(float); N = acc(d, B, a['NORMAL']).astype(float); J = np.hstack([acc(d, B, a[k]) for k in ('JOINTS_0', 'JOINTS_1') if k in a]).astype(int); W = np.hstack([acc(d, B, a[k]).astype(float) / (1 if d['accessors'][a[k]]['componentType'] == 5126 else 255 if d['accessors'][a[k]]['componentType'] == 5121 else 65535) for k in ('WEIGHTS_0', 'WEIGHTS_1') if k in a])
        if Q is not None: S = np.einsum('vk,vkab->vab', W, Q[J]); X = np.einsum('vab,vb->va', S[:, :3, :3], X) + S[:, :3, 3]; N = np.einsum('vab,vb->va', S[:, :3, :3], N); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
        out.append((X, N, acc(d, B, a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None, acc(d, B, p['indices']).reshape(-1, 3).astype(int), p.get('material')))
    return out
if __name__ == '__main__':
    d, B = load(sys.argv[1]); s = float(sys.argv[3]); out = {}
    for a in d['animations']:
        if a['name'].startswith('P_'): X = np.concatenate([q[0] for q in posed(d, B, d['meshes'][0], pose(d, B, a['name'], 0.))]) * s; lo, hi = X.min(0), X.max(0); out[a['name'][2:]] = [round(float(np.linalg.norm(hi - lo)), 1), round(float((lo + hi)[1] / 2), 1)]
    print(out); open(sys.argv[2], 'w').write(json.dumps(out))
