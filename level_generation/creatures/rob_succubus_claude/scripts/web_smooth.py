"""Smooth the skin weights of the thumb web of the holding hand (Witch/Succubus, 2026-12-11: the grip close-ups showed a
sharp skin spike from the thenar to the wrist in the palm views; at the solved fist one web triangle stretched 3.6x,
an edge 0.58 -> 2.12 cm, because a web vertex carried 0.40 Thumb2 + 0.38 Thumb1 beside vertices 0.75 on the hand).

Vertices are welded by position (UV seams split them), so both sides of a seam get the same weights. The web is every
welded vertex with a thumb weight (Thumb1-3 together) between --lo and --hi whose weights are at least 0.9 on the hand
and the thumb, and the hand-dominated vertices next to them. Each of --iters rounds moves a web vertex's weights
--alpha of the way to its neighbours' mean (neighbours outside the web stay as they are); top 4 influences kept,
normalised. Every skinned primitive is processed (run it before the LODs are built).
Usage: web_smooth.py <in glb> <out glb> [--side L] [--iters 6] [--alpha 0.5] [--lo 0.02] [--hi 0.98]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--side', default='L'); ap.add_argument('--iters', type=int, default=6)
ap.add_argument('--alpha', type=float, default=0.5); ap.add_argument('--lo', type=float, default=0.02)
ap.add_argument('--hi', type=float, default=0.98)
a = ap.parse_args()
g = Glb(Path(a.src)); doc = g.json
names = [n.get('name') or '' for n in doc['nodes']]
joints = doc['skins'][0]['joints']
slot = {names[j]: k for k, j in enumerate(joints)}
TH = [slot[f'Bip01 {a.side} Thumb{k}'] for k in (1, 2, 3)]; HAND = slot[f'Bip01 {a.side} Hand']
HT = TH + [HAND]


def append_u16(values):
    values = np.ascontiguousarray(values, dtype=np.uint16)
    g.bin += b'\0' * (-len(g.bin) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': values.nbytes})
    g.bin += values.tobytes()
    doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': 5123,
                             'count': len(values), 'type': 'VEC4'})
    doc['buffers'][0]['byteLength'] = len(g.bin)
    return len(doc['accessors']) - 1


total = 0
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at or 'indices' not in prim: continue
        X = g.accessor(at['POSITION']).astype(float); J = g.accessor(at['JOINTS_0']).astype(np.int64)
        Wt = g.accessor(at['WEIGHTS_0']).astype(float); Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-12)
        if not np.isin(J[Wt > 0], TH).any(): continue
        tri = g.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
        _, grp = np.unique(np.round(X / 1e-5).astype(np.int64), axis=0, return_inverse=True); grp = grp.ravel()
        ng = grp.max() + 1
        # dense weights per welded vertex over the joints that occur
        used = np.unique(J); col = {int(j): c for c, j in enumerate(used)}
        D = np.zeros((ng, len(used))); cnt = np.zeros(ng)
        for c in range(4):
            np.add.at(D, (grp, np.searchsorted(used, J[:, c])), Wt[:, c])
        np.add.at(cnt, grp, 1); D /= cnt[:, None]
        th = D[:, [col[t] for t in TH if t in col]].sum(1)
        ht = D[:, [col[t] for t in HT if t in col]].sum(1)
        nb = [set() for _ in range(ng)]
        for t in grp[tri]:
            for i in range(3):
                for k in range(3):
                    if i != k: nb[t[i]].add(t[k])
        core = (th > a.lo) & (th < a.hi) & (ht >= 0.9)
        web = core.copy()
        for v in np.nonzero(core)[0]:
            for u in nb[v]:
                if ht[u] >= 0.9 and D[u, col[HAND]] > 0.5: web[u] = True
        idx = np.nonzero(web)[0]
        for _ in range(a.iters):
            new = D.copy()
            for v in idx:
                n = list(nb[v])
                if n: new[v] = (1 - a.alpha) * D[v] + a.alpha * D[n].mean(0)
            D = new
        # back to top-4 per vertex
        for v in np.nonzero(web[grp])[0]:
            w = D[grp[v]]; top = np.argsort(-w)[:4]; s = w[top].sum()
            J[v] = used[top]; Wt[v] = w[top] / s
        at['JOINTS_0'] = append_u16(J)
        at['WEIGHTS_0'] = g.append_accessor(Wt.astype(np.float32), 'VEC4')
        total += int(web[grp].sum())
        print('WEB', mesh.get('name'), 'welded web vertices', len(idx), 'of them core', int(core.sum()))
g.write(Path(a.dst))
print('WEBSMOOTH vertices', total, '->', a.dst)
