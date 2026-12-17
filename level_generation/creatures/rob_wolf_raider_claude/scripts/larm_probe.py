"""Where does the left (horn) arm enter the body? Per clip at 48 Hz: left-arm vertices (weight >= 0.3 on B_L_UpperArm,
Forearm, Hand, fingers) against the rider's trunk (piece 4 without the arms), the horn (group 2 piece 2), the rest
of the tack and the wolf body: open-surface depth by the nearest triangle's normal (inside when behind it, within
4 cm), deepest per target with its time and the dominant bone of the deepest vertex.
Usage: python3 larm_probe.py <body glb (one LOD)> <dump npz> [clip ...]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402

BODY, DUMP = sys.argv[1:3]
g = Glb(BODY)
m = Model(g)
CLIPS = sys.argv[3:] or list(m.clips)
names = [n.get('name') for n in g.json['nodes']]
SK = [p for p in m.primitives if p['skinned']]
X0 = np.vstack([p['positions'] for p in SK])
JI = np.vstack([p['joints'] for p in SK])
WT = np.vstack([p['weights'] for p in SK])
TT = np.vstack([p['triangles'] + o for p, o in zip(SK, np.cumsum([0] + [len(p['positions']) for p in SK])[:-1])])
D = np.load(DUMP, allow_pickle=True)
co = D['co']
_, idx = cKDTree(np.c_[co[:, 0], co[:, 2], -co[:, 1]]).query(X0)
piece, group = D['piece'][idx], D['group'][idx]
JN = np.array([names[j] for j in m.joints])
DOM = JN[JI[np.arange(len(JI)), WT.argmax(1)]].astype(str)
UPPER = bool(int(__import__('os').environ.get('UPPER', '1')))
larm_w = np.zeros(len(X0))
for k in range(JI.shape[1]):
    n = JN[JI[:, k]]
    sel = np.isin(n, ['B_L_Forearm', 'B_L_Hand'] + (['B_L_UpperArm'] if UPPER else []))
    sel |= np.char.startswith(n.astype(str), 'B_L_Finger')
    larm_w += np.where(sel, WT[:, k], 0)
LARM = (group == 3) & (larm_w >= 0.3)
ARMISH = np.char.find(DOM, 'Arm') >= 0
ARMISH |= np.char.find(DOM, 'Forearm') >= 0
ARMISH |= np.char.find(DOM, 'Hand') >= 0
ARMISH |= np.char.find(DOM, 'Finger') >= 0
TARGETS = {'trunk': (group == 3) & (piece == 4) & ~ARMISH, 'horn': (group == 2) & (piece == 2),
           'tack': (group == 2) & (piece != 2), 'wolf': group == 0, 'rider_other': (group == 3) & (piece != 4)}


def tris(mask):
    return TT[mask[TT].all(1)]


TS = {k: tris(v) for k, v in TARGETS.items()}
for clip in CLIPS:
    dur = m.clip_times(clip)[-1]
    best = {}
    for t in np.arange(0, dur + 1e-6, 1 / 48):
        W = m.world(m.sample(clip, float(t)))
        pal = W[m.joints] @ m.inverse_binds
        X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', WT, pal[JI]), np.c_[X0, np.ones(len(X0))])[:, :3]
        Q = X[LARM]
        tree = cKDTree(Q)
        for k, T in TS.items():
            if len(T) == 0:
                continue
            near = tree.query(X[T].mean(1), distance_upper_bound=0.06)[0] < np.inf
            T = T[near]
            if len(T) == 0:
                continue
            sd = G.point_tri_signed(Q, X, T)
            sd = np.where(np.abs(sd) < 0.04, sd, 1.0)
            i = int(np.argmin(sd))
            if sd[i] < 0 and (k not in best or -sd[i] > best[k][0]):
                best[k] = (-sd[i], round(float(t), 3), DOM[np.nonzero(LARM)[0][i]], int((sd < -0.002).sum()))
    print(clip, {k: (round(v[0] * 1000, 1), v[1], v[2], v[3]) for k, v in best.items()})
