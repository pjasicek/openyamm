"""Lane F1 (gorgon): per Attack frame, the StringNock position in the Bow frame and the nearest left-hand skin point to
the string, in the Bow frame (x riser->string, y along riser, z palmar), cm. Usage: string_probe.py <body glb> [clip]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
clip = sys.argv[2] if len(sys.argv) > 2 else 'Attack'
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
prim = [p for p in m.primitives if p['skinned']][0]
dom = prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]
str_k = [k for k, n in enumerate(jn) if n.startswith('String')]
hand_k = [k for k, n in enumerate(jn) if n.endswith('_L') and any(s in n for s in ('Hand', 'Index', 'Middle', 'Ring',
                                                                                      'Pinky', 'Thumb'))]
is_s, is_h = np.isin(dom, str_k), np.isin(dom, hand_k)
remap = np.full(len(dom), -1)
remap[is_s] = np.arange(is_s.sum())
tt = remap[prim['triangles']]
tt = tt[(tt >= 0).all(1)]
edges = np.unique(np.sort(np.r_[tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]], 1), axis=0)
T = np.linspace(0, 1, 161)
P4 = np.c_[prim['positions'], np.ones(len(dom))]


def skin(pal, sel):
    return np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', prim['weights'][sel], pal[prim['joints'][sel]]),
                     P4[sel])[:, :3]


dur = m.clip_times(clip)[-1]
for t in np.linspace(0, dur, int(round(dur * 24)) + 1):
    W = m.world(m.sample(clip, float(t)))
    pal = W[m.joints] @ m.inverse_binds
    Sv = skin(pal, is_s)
    pts = (Sv[edges[:, 0]][:, None] * (1 - T)[None, :, None] + Sv[edges[:, 1]][:, None] * T[None, :, None]).reshape(-1, 3)
    Hv = skin(pal, is_h)
    d, idx = cKDTree(pts).query(Hv)
    j = int(d.argmin())
    B = W[ni['Bow']]
    Bi = np.linalg.inv(B)
    nock = (Bi @ np.r_[W[ni['StringNock']][:3, 3], 1])[:3]
    hp = (Bi @ np.r_[Hv[j], 1])[:3]
    sp = (Bi @ np.r_[pts[idx[j]], 1])[:3]
    sc = float(np.cbrt(abs(np.linalg.det(B[:3, :3]))))
    print(f'{t:5.3f} clear {d[j] * 100:5.2f} nock {np.round(nock * sc * 100, 1)} hand {np.round(hp * sc * 100, 1)} '
          f'({jn[dom[is_h][j]]}) string {np.round(sp * sc * 100, 1)}')
