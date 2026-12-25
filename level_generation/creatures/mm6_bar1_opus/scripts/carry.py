"""carry.py <finished old export> <old lod0.glb> <new lod0.glb> <out>: new joint weights and clips into a finished export, everything else stays (meshes, UVs, textures, far levels).
Every vertex of every level and shadow mesh is a vertex of LOD0 (moved up to 15 mm inwards by lods.py, never re-weighted): it is found again by its old weights and its place and takes the new weights of that vertex."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parents[2] / 'tools'), str(P.parent / 'lod_repair_claude/scripts')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb
from scipy.spatial import cKDTree
fin, old, new = (Glb(Path(x)) for x in sys.argv[1:4]); A = lambda g, p, k: g.acc(p['attributes'][k]); key = lambda g, p: np.c_[A(g, p, 'JOINTS_0').astype(float), A(g, p, 'WEIGHTS_0').round(5)]
O = [m for m in old.d['meshes'] if 'Shadow' not in m['name'] and 'LOD' not in m['name']][0]['primitives']; N = [m for m in new.d['meshes'] if m['name'] == old.d['meshes'][0]['name']][0]['primitives']
for p, q in zip(O, N):
    for k in ('POSITION', 'NORMAL', 'TEXCOORD_0'): assert np.array_equal(A(old, p, k), A(new, q, k)), k
    assert np.array_equal(old.acc(p['indices']), new.acc(q['indices']))
V0 = np.vstack([A(old, p, 'POSITION') for p in O]).astype(float); K0 = np.vstack([key(old, p) for p in O]); J1 = np.vstack([A(new, q, 'JOINTS_0') for q in N]); W1 = np.vstack([A(new, q, 'WEIGHTS_0') for q in N]); S = 3.   # weights count in metres: a different row is always further away than a moved vertex
FE = lambda V, K: np.c_[V, row(K) * S]
nj = len(new.d['skins'][0]['joints'])
def row(K): r = np.zeros((len(K), nj)); [np.add.at(r, (np.arange(len(K)), K[:, i].astype(int)), K[:, 4 + i]) for i in range(4)]; return r
T = cKDTree(FE(V0, K0)); worst = 0
for m in fin.d['meshes']:
    for p in m['primitives']:
        V = A(fin, p, 'POSITION').astype(float); d, i = T.query(FE(V, key(fin, p))); dw = np.abs(row(key(fin, p)) - row(K0[i])).max(); dv = np.linalg.norm(V - V0[i], axis=1).max(); assert dw < 2e-4 and dv < .0165, (m['name'], dw, dv)
        ch = np.abs(row(np.c_[J1[i], W1[i]]) - row(K0[i])).max(1) > 1e-3; p['attributes'] = {**p['attributes'], 'JOINTS_0': fin.add(J1[i], 'VEC4', 5121), 'WEIGHTS_0': fin.add(W1[i], 'VEC4')}; print(f"{m['name']:24s} vertices {len(V):5d} new weights {int(ch.sum()):4d} moved mm {1e3 * dv:.1f}")
nm = lambda g: [(x.get('name'), x.get('translation'), x.get('rotation')) for x in g.d['nodes'][:nj + 3]]; assert nm(fin) == nm(new); an = []
for a in new.d['animations']:
    memo = {}; f = lambda i: memo.setdefault(i, None) if memo.get(i) is not None else memo.__setitem__(i, fin.add(new.acc(i), new.d['accessors'][i]['type'], new.d['accessors'][i]['componentType'], 'min' in new.d['accessors'][i])) or memo[i]
    an.append({**a, 'samplers': [{**s, 'input': f(s['input']), 'output': f(s['output'])} for s in a['samplers']]})
fin.d['animations'] = an; B = compact(fin.d, fin.B); write_glb(Path(sys.argv[4]), fin.d, bytes(B)); print('WROTE', sys.argv[4], Path(sys.argv[4]).stat().st_size, 'clips', [a['name'] for a in an])
