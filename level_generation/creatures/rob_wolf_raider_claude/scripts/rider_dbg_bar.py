"""Debug: per left-hand bone, the deepest skin inside the saddle horn in the solved pose (full skinning), and whether
the horn mesh is closed. Usage: python3 rider_dbg_bar.py"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402


def gl2bl(P):
    P = np.asarray(P, float)
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)


g = Glb(str(N / 'export' / 'check' / 'rider_v1_check.glb'))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
W0 = m.world({})
HEAD = {nm: gl2bl(W0[i][:3, 3]) for i, nm in enumerate(names)}
PAR = {nm: (names[m.parent[i]] if m.parent[i] >= 0 else None) for i, nm in enumerate(names)}
JN = [names[j] for j in m.joints]
SK = [p for p in m.primitives if p['skinned']]
X0 = gl2bl(np.vstack([p['positions'] for p in SK]))
JI = np.vstack([p['joints'] for p in SK])
WT = np.vstack([p['weights'] for p in SK])
TT = np.vstack([p['triangles'] + o for p, o in zip(SK, np.cumsum([0] + [len(p['positions']) for p in SK])[:-1])])
D = np.load(N / 'work' / 'rider_pose_v1.npz', allow_pickle=True)
idx = cKDTree(D['co']).query(X0)[1]
piece, group = D['piece'][idx], D['group'][idx]
DOM = np.array(JN)[JI[np.arange(len(JI)), WT.argmax(1)]].astype(str)
SOL = json.load(open(N / 'work' / 'rider_solve_v1.json'))
DL = {k: np.array(v) for k, v in SOL['deltas'].items()}
DC, PH = {}, {}


def dcum(nm):
    if nm is None or not nm.startswith('B_'):
        return np.eye(3)
    if nm not in DC:
        DC[nm] = dcum(PAR[nm]) @ DL.get(nm, np.eye(3))
    return DC[nm]


def phead(nm):
    if nm not in PH:
        p = PAR[nm]
        PH[nm] = HEAD[nm].copy() if p is None or not p.startswith('B_') else phead(p) + dcum(p) @ (HEAD[nm] - HEAD[p])
    return PH[nm]


Rj = np.array([dcum(nm) if nm.startswith('B_') else np.eye(3) for nm in JN])
Pj = np.array([phead(nm) if nm.startswith('B_') else HEAD[nm] for nm in JN])
Hj = np.array([HEAD[nm] for nm in JN])
X = np.zeros_like(X0)
for k in range(JI.shape[1]):
    j = JI[:, k]
    X += WT[:, k, None] * (np.einsum('vij,vj->vi', Rj[j], X0 - Hj[j]) + Pj[j])
barm = (group == 2) & (piece == 2)
T_BAR = TT[barm[TT].all(1)]
E = np.sort(np.vstack([T_BAR[:, [0, 1]], T_BAR[:, [1, 2]], T_BAR[:, [2, 0]]]), axis=1)
_, cnt = np.unique(E, axis=0, return_counts=True)
print('bar triangles', len(T_BAR), 'edges used once', int((cnt == 1).sum()), 'more than twice', int((cnt > 2).sum()))
# a probe on the bar's centreline
bar = X0[barm]
cen = bar[np.abs(bar[:, 0] - 0.2) < 0.03].mean(0)
print('winding at a centreline point', round(float(G.winding(cen[None], X0, T_BAR)[0]), 3), cen.round(3))
other = np.where((group != 3) & ~barm)[0]
tree = cKDTree(X0[other])
for x in (0.10, 0.15, 0.20, 0.25, 0.30):
    s = bar[np.abs(bar[:, 0] - x) < 0.02]
    c = s.mean(0)
    low = s[:, 2].min()
    probes = np.array([[x, c[1], z] for z in np.arange(low - 0.001, low - 0.12, -0.01)])
    d, j = tree.query(probes)
    hit = np.where(d < 0.02)[0]
    print(f'bar x {x:.2f}: centre z {c[2]:.3f}, underside z {low:.3f}, y {c[1]:.3f}; first other geometry below at '
          f'{(low - probes[hit[0], 2]) * 100 if len(hit) else 99:.1f} cm (group {group[other[j[hit[0]]]] if len(hit) else -1}, '
          f'piece {piece[other[j[hit[0]]]] if len(hit) else -1})')
# wolf normals: outward? probes above the back and beside the flank
WOLFV = np.where(np.isin(group, [0, 1]))[0]
T_W = TT[np.isin(group, [0, 1])[TT].all(1)]
vn = np.zeros_like(X0)
fn = np.cross(X0[T_W[:, 1]] - X0[T_W[:, 0]], X0[T_W[:, 2]] - X0[T_W[:, 0]])
for cc in range(3):
    np.add.at(vn, T_W[:, cc], fn)
vn = vn[WOLFV] / np.maximum(np.linalg.norm(vn[WOLFV], axis=1, keepdims=True), 1e-12)
wt = cKDTree(X0[WOLFV])
for pr in ([0.0, 1.2, 2.6], [0.9, 1.0, 1.4], [0.0, -1.4, 2.2], [0.2, -0.3, 1.9]):
    d, j = wt.query(np.array(pr))
    print('probe', pr, 'nearest wolf', X0[WOLFV][j].round(3), 'd', round(float(d), 3), 'normal.dot',
          round(float((np.array(pr) - X0[WOLFV][j]) @ vn[j]), 3))
# horn signed by its centreline cylinder
bins = np.arange(bar[:, 0].min(), bar[:, 0].max() + 1e-6, 0.04)
cl = np.array([bar[(bar[:, 0] >= x) & (bar[:, 0] < x + 0.08)].mean(0) for x in bins[:-1]
               if ((bar[:, 0] >= x) & (bar[:, 0] < x + 0.08)).sum() >= 4])
tg = np.array([(cl[min(i + 1, len(cl) - 1)] - cl[max(i - 1, 0)]) / np.linalg.norm(cl[min(i + 1, len(cl) - 1)]
                                                                                  - cl[max(i - 1, 0)])
               for i in range(len(cl))])
Rl = []
for c_, t_ in zip(cl, tg):
    v_ = bar[np.abs((bar - c_) @ t_) < 0.04] - c_
    Rl.append(float(np.percentile(np.linalg.norm(v_ - np.outer(v_ @ t_, t_), axis=1), 75)))
Rl = np.array(Rl)
print('centreline', np.round(cl, 3).tolist())
print('local R cm', np.round(Rl * 100, 2).tolist())
for nm in sorted(set(DOM[np.char.startswith(DOM, 'B_L_Finger') | (DOM == 'B_L_Hand')])):
    sel = np.where((DOM == nm) & (group == 3))[0]
    P = X[sel]
    kc = cKDTree(cl).query(P)[1]
    v = P - cl[kc]
    rg = np.linalg.norm(v - np.einsum('ij,ij->i', v, tg[kc])[:, None] * tg[kc], axis=1)
    d = G.point_tri_distance(P, X0, T_BAR)
    sdb = np.where(rg < Rl[kc], -d, d)
    dw, j = wt.query(P)
    sdw = np.where(np.einsum('ij,ij->i', P - X0[WOLFV][j], vn[j]) < 0, -dw, dw)
    print(f'{nm:18s} bar sd min {sdb.min() * 100:6.2f} (r {rg[np.argmin(sdb)] * 100:5.2f} vs R '
          f'{Rl[kc[np.argmin(sdb)]] * 100:5.2f})  wolf sd min {sdw.min() * 100:6.2f}')
