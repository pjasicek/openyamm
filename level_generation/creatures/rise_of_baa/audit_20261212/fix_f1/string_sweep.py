"""Lane F1 (gorgon): bowstring-to-hand clearance under trial shifts of the Bow socket, given along the bow's own axes
(x = riser to string, y = along the riser, z = out of the bow plane), cm, applied as a constant offset to the socket's
translation in its parent (hand) frame (the string joints are the socket's children and follow). Reports the minimum
clearance over each clip's held frames and where it happens, plus the nearest hand region.
Usage: string_sweep.py <body glb> <socket> <string regex> <hand joint> "<x,y,z cm>" [...] [--clips Attack,Standing]"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

argv = sys.argv[1:]
clips_arg = None
if '--clips' in argv:
    i = argv.index('--clips')
    clips_arg = argv[i + 1].split(',')
    del argv[i:i + 2]
body, sock, sreg, hand_name = argv[:4]
shifts = [np.array([float(v) for v in s.split(',')]) / 100.0 for s in argv[4:]]
g = Glb(body)
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
jk = {j: k for k, j in enumerate(m.joints)}
S = ni[sock]
H = ni[hand_name]
sre = re.compile(sreg)
str_k = [k for k, n in enumerate(jn) if sre.search(n)]
hand_nodes = set()
st = [H]
while st:
    x = st.pop()
    if x == S:
        continue
    hand_nodes.add(x)
    st.extend(g.json['nodes'][x].get('children', []))
hand_k = [jk[x] for x in hand_nodes if x in jk and not sre.search(names[x])]
prim = [p for p in m.primitives if p['skinned']][0]
dom = prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]
is_s = np.isin(dom, str_k)
is_h = np.isin(dom, hand_k)
remap = np.full(len(dom), -1)
remap[is_s] = np.arange(is_s.sum())
tt = remap[prim['triangles']]
tt = tt[(tt >= 0).all(1)]
edges = np.unique(np.sort(np.r_[tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]], 1), axis=0)
T = np.linspace(0, 1, 161)
P4 = np.c_[prim['positions'], np.ones(len(dom))]


def skin(pal, sel):
    J, Wt = prim['joints'][sel], prim['weights'][sel]
    return np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', Wt, pal[J]), P4[sel])[:, :3]


rest_rot = None
for clip in clips_arg or list(m.clips):
    dur = m.clip_times(clip)[-1]
    times = np.linspace(0, dur, max(2, int(round(dur * 48)) + 1))
    res = {i: (99.0, 0.0, '') for i in range(len(shifts))}
    for t in times:
        pose = m.sample(clip, float(t))
        for i, sh in enumerate(shifts):
            p2 = dict(pose)
            loc = p2.get(S)
            Wl = m.world(pose)
            R = Wl[S][:3, :3] / np.linalg.norm(Wl[S][:3, :3], axis=0)
            Ph = Wl[H][:3, :3]
            d_par = np.linalg.solve(Ph, R @ sh)  # bow-axis shift into the hand's local frame
            W = Wl.copy()
            # move the socket subtree rigidly by the world shift R @ sh
            sub = [S]
            k = 0
            while k < len(sub):
                sub.extend(g.json['nodes'][sub[k]].get('children', []))
                k += 1
            for x in sub:
                W[x][:3, 3] += R @ sh
            pal = W[m.joints] @ m.inverse_binds
            Sv = skin(pal, is_s)
            pts = (Sv[edges[:, 0]][:, None] * (1 - T)[None, :, None] + Sv[edges[:, 1]][:, None] * T[None, :, None])
            Hv = skin(pal, is_h)
            d, idx = cKDTree(pts.reshape(-1, 3)).query(Hv)
            j = int(d.argmin())
            if d[j] < res[i][0]:
                hv_dom = jn[dom[is_h][j]]
                res[i] = (float(d[j]), float(t), hv_dom)
    for i, sh in enumerate(shifts):
        c, t, where = res[i]
        print(f'{clip:10s} shift {np.round(sh * 100, 2)} cm: string clearance {c * 100:5.2f} cm at {t:.3f} s ({where})')
