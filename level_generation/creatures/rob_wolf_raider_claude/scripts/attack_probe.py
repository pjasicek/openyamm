"""What does the scimitar enter in AttackMelee? At 48 Hz over the given window: blade and hilt winding numbers against
every rider piece (and the wolf groups), deepest per piece. Usage: python3 attack_probe.py <body glb (one LOD)>
<prop glb> <dump npz> [t0 t1] [clip]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402

BODY, PROP, DUMP = sys.argv[1:4]
t0, t1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, 0.8)
CLIP = sys.argv[6] if len(sys.argv) > 6 else 'AttackMelee'
g = Glb(BODY)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
SK = [p for p in m.primitives if p['skinned']]
X0 = np.vstack([p['positions'] for p in SK])
JI = np.vstack([p['joints'] for p in SK])
WT = np.vstack([p['weights'] for p in SK])
TT = np.vstack([p['triangles'] + o for p, o in zip(SK, np.cumsum([0] + [len(p['positions']) for p in SK])[:-1])])
D = np.load(DUMP, allow_pickle=True)
co = D['co']
_, idx = cKDTree(np.c_[co[:, 0], co[:, 2], -co[:, 1]]).query(X0)
piece, group = D['piece'][idx], D['group'][idx]
JN = [names[j] for j in m.joints]
DOM = np.array(JN)[JI[np.arange(len(JI)), WT.argmax(1)]].astype(str)
pm = Model(Glb(PROP))
PJ = pm.primitives[0]['positions']
blade = PJ[:, 1] > 0.33
sock = ni['Sword']
keys = sorted({(int(group[v]), int(piece[v])) for v in range(len(X0))})
best = {}
for t in np.arange(t0, t1 + 1e-6, 1 / 48):
    W = m.world(m.sample(CLIP, float(t)))
    pal = W[m.joints] @ m.inverse_binds
    X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', WT, pal[JI]), np.c_[X0, np.ones(len(X0))])[:, :3]
    S = (np.c_[PJ, np.ones(len(PJ))] @ W[sock].T)[:, :3]
    for gk, pk in keys:
        sel = (group == gk) & (piece == pk)
        if gk == 3 and pk == 4:
            for part, msk in (('arms', np.char.find(DOM, '_UpperArm') >= 0), ('forearms', np.char.find(DOM, 'Forearm') >= 0),
                              ('hands', (np.char.find(DOM, 'Hand') >= 0) | (np.char.find(DOM, 'Finger') >= 0))):
                pass
        T = TT[sel[TT].all(1)]
        if len(T) < 4:
            continue
        for nm, Q in (('blade', S[blade]), ('hilt', S[~blade])):
            w = np.abs(G.winding(Q, X, T))
            k = w > 0.5
            if k.any():
                dep = float(G.point_tri_distance(Q[k], X, T).max())
                key = (nm, gk, pk)
                if key not in best or dep > best[key][0]:
                    dom = np.unique(DOM[sel], return_counts=True)
                    best[key] = (dep, round(float(t), 4), int(k.sum()), dom[0][np.argmax(dom[1])])
for (nm, gk, pk), (dep, t, n, dom) in sorted(best.items(), key=lambda kv: -kv[1][0]):
    print(f'{nm:5s} in group {gk} piece {pk:3d} ({dom}): {dep * 100:.1f} cm, {n} pts, t {t}')
