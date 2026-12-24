"""cover.py <triangles>: closes what see_parts.py saw through: the faces most often seen from behind (work/tmp/holes_*.json) get a turned twin .3 mm inside with the same weights, material lining. Works on
work/rig.npz (twins of an earlier run are dropped first); cloak faces are left alone, they have their lining. Afterwards export_plain.py and see_parts.py again. Run with claude_shared/gltf_venv."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); n = int(sys.argv[1]); mats = [str(x) for x in g['mats']]; parts = [str(x) for x in g['parts']]
if 'twin' in g: k = ~g['twin']; nv = int(g['nv']); g['f'], g['mat'] = g['f'][k], g['mat'][k]; [g.__setitem__(x, g[x][:nv]) for x in ('v', 'w', 'part')]
F, V = g['f'], g['v']; hit = np.zeros(len(F))
for f in (P / 'work/tmp').glob('holes_*.json'):
    for i, c in json.loads(f.read_text()).items(): hit[int(i)] += c if int(i) < len(F) else 0
base = np.array([p.split('.')[0] for p in parts])[g['part'][F[:, 0]]]; hit[np.isin(base, ('Cloak', 'Dagger', 'Eye'))] = 0; hit[g['mat'] == mats.index('lining')] *= 1
# whole patches instead of single triangles: a face next to well hit ones counts a share of their hits
e = {}; [e.setdefault(tuple(sorted((f[a], f[(a + 1) % 3]))), []).append(i) for i, f in enumerate(F) for a in range(3)]; near = np.zeros(len(F))
for q in e.values():
    if len(q) == 2: near[q[0]] += hit[q[1]]; near[q[1]] += hit[q[0]]
s = np.where(hit + near > 0, hit + .25 * near, 0); s[np.isin(base, ('Cloak', 'Dagger', 'Eye'))] = 0; o = np.argsort(-s)[:n]; o = o[s[o] > 0]; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V); [np.add.at(vn, F[:, a], fn) for a in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None]
u, inv = np.unique(F[o], return_inverse=True); b = len(V); T = inv.reshape(-1, 3)[:, ::-1] + b; g['nv'] = b; g['twin'] = np.r_[np.zeros(len(F), bool), np.ones(len(o), bool)]; g['v'] = np.r_[V, V[u] - .0003 * vn[u]]; g['w'] = np.r_[g['w'], g['w'][u]]; g['part'] = np.r_[g['part'], g['part'][u]]; g['f'] = np.r_[F, T]; g['mat'] = np.r_[g['mat'], np.full(len(o), mats.index('lining'))]
np.savez_compressed(P / 'work/rig.npz', **g); names, c = np.unique(base[o], return_counts=True); print('COVER', len(o), 'twins', dict(zip(names.tolist(), c.tolist())), 'hits covered', int(hit[o].sum()), 'of', int(hit.sum()), '; triangles', len(g['f']))
