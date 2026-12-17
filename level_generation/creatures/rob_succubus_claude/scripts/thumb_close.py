"""Close the thumb over a solved fist (Witch v6, 2026-12-11: the grip gate passed, but the close-ups showed the thumb
straight out beside the handle: fist_solve_rob.py's thumb rested its base on the index's knuckle skin and its outer
joint at -10 deg, 3-6 cm off the handle axis, so the gate's thumb-to-finger contact held while the thumb stuck out).

On a solved GLB (names mirrored: the holding hand is 'Bip01 R'), at --clip t=0, with the fingers as they are:
the thumb's root turns freely (rotation vector about its joint) and its two outer joints flex about a hinge set at the
start (perpendicular to the distal bone and the handle point nearest the tip, so a positive flex closes the thumb toward
the handle), Powell from several starts, so that
- the distal phalanx lies on the fingers' backs or the handle: every distal skin vertex within --lie cm of index/middle
  skin or of the handle surface, the nearest one touching (0.05 cm),
- the middle phalanx lies close too (within 2 x --lie),
- nothing goes into the handle or into the finger skin (0.12 cm, unless already that close at the start),
- the tip comes over the index's middle phalanx (its skin centroid within --reach cm of the thumb tip's centroid),
- with the smallest turn.
The thumb is one constant pose: every clip's rotation keys of the three thumb joints and their rest rotations become the
solved local rotations. Usage: thumb_close.py <in glb> <prop ref glb> <out glb> --socket Wand --radius 0.0073
[--lie 0.5] [--reach 1.6] [--clip Standing] [--side R]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('prop'); ap.add_argument('dst')
ap.add_argument('--socket', required=True); ap.add_argument('--radius', type=float, required=True)
ap.add_argument('--lie', type=float, default=0.5); ap.add_argument('--reach', type=float, default=1.6)
ap.add_argument('--clip', default='Standing'); ap.add_argument('--side', default='R')
a = ap.parse_args()
R = a.radius; LIE = a.lie / 100; REACH = a.reach / 100; GAP = 0.0005; SKIN = 0.0012
g = Glb(Path(a.src)); doc = g.json; m = Model(g)
names = [n.get('name') or '' for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
T = [ni[f'Bip01 {a.side} Thumb{k}'] for k in (1, 2, 3)]
W = m.world(m.sample(a.clip, 0.0))
pg = Glb(Path(a.prop))
pv = np.concatenate([pg.accessor(p['attributes']['POSITION']) for me in pg.json['meshes'] for p in me['primitives']])
S = W[ni[a.socket]]; X = (np.c_[pv, np.ones(len(pv))] @ S.T)[:, :3]
C = X.mean(0); A = np.linalg.svd(X - C)[2][0]


def radial(P):
    v = P - C; s = v @ A; return np.linalg.norm(v - np.outer(s, A), axis=1), s


def unit(v): return v / np.linalg.norm(v)


slot = {node: k for k, node in enumerate(m.joints)}
pal = W[m.joints] @ m.inverse_binds
jn = np.array([names[j] for j in m.joints])
# thumb vertices (any thumb weight) and the fixed finger skin (index and middle)
tv, fin, idx2 = [], [], []
for p in m.primitives:
    if not p['skinned']: continue
    hp = np.c_[p['positions'], np.ones(len(p['positions']))]
    dom = jn[p['joints'][np.arange(len(hp)), p['weights'].argmax(1)]]
    tw = sum(p['weights'] * (p['joints'] == slot[t]) for t in T).sum(1)
    sel = tw > 0.02
    tv.append((hp[sel], p['joints'][sel], p['weights'][sel], dom[sel]))
    posed = np.einsum('vk,vkij,vj->vi', p['weights'], pal[p['joints']], hp)[:, :3]
    fsel = np.isin(dom, [f'Bip01 {a.side} {f}{k}' for f in ('Index', 'Middle') for k in (1, 2, 3)])
    fin.append(posed[fsel]); idx2.append(posed[dom == f'Bip01 {a.side} Index2'])
hp = np.concatenate([t[0] for t in tv]); tj = np.concatenate([t[1] for t in tv]); tw_ = np.concatenate([t[2] for t in tv])
tdom = np.concatenate([t[3] for t in tv])
fin = np.concatenate(fin); tree = cKDTree(fin); idx2c = np.concatenate(idx2).mean(0)
distal = tdom == names[T[2]]; middle = tdom == names[T[1]]
print('THUMB vertices', len(hp), 'distal', int(distal.sum()), 'middle', int(middle.sum()), 'finger skin', len(fin))


def aff(Rm, o):
    M = np.eye(4); M[:3, :3] = Rm; M[:3, 3] = o - Rm @ o; return M


def rot(axis, ang): return Rotation.from_rotvec(unit(axis) * ang).as_matrix()


o = [W[t][:3, 3] for t in T]
tip0 = None


def thumb_world(x):
    Q1 = Rotation.from_rotvec(x[:3]).as_matrix()
    A1 = aff(Q1, o[0]); Wt = [A1 @ W[t] for t in T]
    A2 = aff(rot(Q1 @ HINGE, x[3]), Wt[1][:3, 3]); Wt[1] = A2 @ Wt[1]; Wt[2] = A2 @ Wt[2]
    A3 = aff(rot(Q1 @ HINGE, x[4]), Wt[2][:3, 3]); Wt[2] = A3 @ Wt[2]
    return Wt


def posed(Wt):
    P = pal.copy()
    for t, Wn in zip(T, Wt): P[slot[t]] = Wn @ m.inverse_binds[slot[t]]
    return np.einsum('vk,vkij,vj->vi', tw_, P[tj], hp)[:, :3]


X0 = posed([W[t] for t in T])
tipc = X0[distal].mean(0)
r_t, s_t = radial(tipc[None]); near = C + A * s_t[0]
HINGE = unit(np.cross(unit(tipc - o[2] if np.linalg.norm(tipc - o[2]) > 1e-4 else o[2] - o[1]), near - o[2]))
d0 = tree.query(X0)[0]
allow = np.minimum(SKIN, d0)


def cost(x):
    X = posed(thumb_world(x))
    r, _ = radial(X); d = tree.query(X)[0]
    sup = np.minimum(d, r - R)
    c = 4.0 * (sup[distal].min() - GAP) ** 2
    c += 2.0 * float(np.mean(np.clip(sup[distal] - LIE, 0, None) ** 2))
    c += 1.0 * float(np.mean(np.clip(sup[middle] - 2 * LIE, 0, None) ** 2))
    c += 400.0 * float(np.sum(np.clip(R - r, 0, None) ** 2))
    c += 100.0 * float(np.sum(np.clip(allow - d, 0, None) ** 2))
    c += 2.0 * max(0.0, float(np.linalg.norm(X[distal].mean(0) - idx2c)) - REACH) ** 2
    c += 1e-5 * float(x[:3] @ x[:3])
    c += 10 * float(np.sum(np.clip(-0.35 - x[3:], 0, None) ** 2 + np.clip(x[3:] - 1.6, 0, None) ** 2))
    return c


def report(x):
    X = posed(thumb_world(x)); r, _ = radial(X); d = tree.query(X)[0]; sup = np.minimum(d, r - R)
    return {'root_turn_deg': round(float(np.degrees(np.linalg.norm(x[:3]))), 1),
            'flex_deg': [round(float(np.degrees(v)), 1) for v in x[3:]],
            'distal_support_cm': {'min': round(float(sup[distal].min()) * 100, 2), 'max': round(float(sup[distal].max()) * 100, 2)},
            'middle_support_cm_max': round(float(sup[middle].max()) * 100, 2),
            'distal_axis_r_cm': round(float(np.median(r[distal])) * 100, 2),
            'tip_to_index_middle_phalanx_cm': round(float(np.linalg.norm(X[distal].mean(0) - idx2c)) * 100, 2),
            'sink_handle_cm': round(float(max(0.0, (R - r).max())) * 100, 2),
            'into_fingers_cm': round(float(max(0.0, (allow - d).max())) * 100, 2)}


x0 = np.zeros(5)
print('BEFORE', report(x0), flush=True)
rng = np.random.default_rng(11)
best = None
for st in [x0, np.r_[0, 0, 0, 0.6, 0.6]] + [np.r_[rng.normal(0, 0.35, 3), rng.uniform(0, 1.2, 2)] for _ in range(10)]:
    res = minimize(cost, st, method='Powell', options={'xtol': 1e-4, 'ftol': 1e-12, 'maxfev': 4000})
    if best is None or res.fun < best.fun: best = res
rep = report(best.x); print('AFTER', rep, 'cost', best.fun, flush=True)
Wt = thumb_world(best.x)
Wall = W.copy()
for t, Wn in zip(T, Wt): Wall[t] = Wn
Rn = lambda M: M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0, keepdims=True)  # noqa: E731
for t in T:
    q = matrix_quaternion(Rn(Wall[m.parent[t]]).T @ Rn(Wall[t])); q = [float(v) for v in q / np.linalg.norm(q)]
    doc['nodes'][t]['rotation'] = q
    for anim in doc['animations']:
        for ch in anim['channels']:
            if ch['target']['node'] == t and ch['target']['path'] == 'rotation':
                smp = anim['samplers'][ch['sampler']]
                n = len(g.accessor(smp['input']))
                smp['output'] = g.append_accessor(np.tile(q, (n, 1)).astype(np.float32), 'VEC4')
g.write(Path(a.dst))
Path(str(a.dst) + '.thumb.json').write_text(json.dumps(rep, indent=1))
print('THUMB WROTE', a.dst)
