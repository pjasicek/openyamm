#!/usr/bin/env python3
"""Tabard cloth layer (gltf venv), Archdevil: the front and back leather panels hang from the belt on two-link chains
(`Tabard_F1`-`F2`, `Tabard_B1`-`B2`, children of the pelvis; rig_ad.py). In every clip, at 48 keys a second:
- collision: in the pelvis's sagittal plane each link swings out (front panel forward, back panel back) far enough to
  keep its rest clearance to the legs: sample points along both thighs and shins (radius 9 / 6.5 cm) within the link's
  reach push the link's angle up by the change of their tangent angle against the rest pose (link 1 from the thighs
  and knees, link 2 from what lies past link 1: the knee, the shin, a heel kicked up behind);
- gravity: the free angle follows `GRAV` of the pelvis's tilt against world down (stiff leather, not a curtain);
- follow-through: the free angle runs through a damped spring (`K`, `ZETA`), and the collision angle is a floor under
  it (a push is immediate, the return swings). Loops (`LOOPS`) run three times and keep the last pass, so the seam
  matches; one-shots start at rest;
- a2 (coordinator: the Walking swing over the 12 % region limit, the back panel folding at its hinge): damping
  `ZETA` 0.45 -> 0.75 and `GRAV` 0.45 -> 0.35; the hinge between the links bends at most `MAX_REL` (28 deg): a larger
  push (a heel kicked up behind) raises link 1's floor instead, so the panel swings as a whole; both links' keys go
  through a 5-tap binomial low-pass (wrapping on loops), the collision floors kept under them;
- floor: runs after the floor pass (the corpse already grounded); where the posed panel would dip under the floor
  (y < `FLOOR_GAP`; Death, Dead) link 1 takes the feasible swing nearest its wanted one (link 2 keeps its bend), searched
  with the panel's own skinned vertices.
Writes rotation channels for the four bones (replacing any). Args: <in glb> <out glb> [report json]"""
import json, os, sys
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

IN, OUT = sys.argv[1:3]
REP = sys.argv[3] if len(sys.argv) > 3 else None
FPS = 48.0
LOOPS = ('Standing', 'Walking', 'Running', 'Backpedal', 'BackpedalRun')
GRAV = 0.35
K, ZETA = 90.0, 0.75            # spring stiffness (1/s^2) and damping ratio of the free swing (a2: 0.45 -> 0.75)
MAX_REL = np.radians(float(__import__('os').environ.get('TABARD_MAX_REL', '28')))   # hinge bend between the links
LP = np.array([1, 4, 6, 4, 1], float) / 16     # low-pass on the keys (binomial, 5 taps at 48 fps)


def lowpass(a, loop):
    """Binomial low-pass of a key track: wraps on loops, holds the ends on one-shots."""
    p = len(LP) // 2
    ext = np.r_[a[-p - 1:-1], a, a[1:p + 1]] if loop and len(a) > 2 * p + 1 else np.r_[[a[0]] * p, a, [a[-1]] * p]
    return np.convolve(ext, LP, 'valid')
R_THIGH, R_SHIN = 0.09, 0.065
MARGIN = np.radians(2.0)
FLOOR_GAP = 0.006
m = Model(Glb(IN)); doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]
ix = {n: i for i, n in enumerate(names)}
B = 'Bip01 '
PEL = ix[B + 'Pelvis']
CH = {'F': (ix['Tabard_F1'], ix['Tabard_F2'], +1), 'B': (ix['Tabard_B1'], ix['Tabard_B2'], -1)}
W0 = m.world({})
Rp0 = W0[PEL][:3, :3] / np.linalg.norm(W0[PEL][:3, :3], axis=0)
fw = Rp0.T @ np.array([0, 0, 1.0]); dn = Rp0.T @ np.array([0, -1.0, 0])
fw -= dn * fw.dot(dn); fw /= np.linalg.norm(fw)


def local_pts(Wt):
    """Leg sample points and radii in the pelvis frame."""
    Pi = np.linalg.inv(Wt[PEL])
    pts, rad = [], []
    for s in 'LR':
        th, ca, fo = (Wt[ix[B + f'{s} {j}']][:3, 3] for j in ('Thigh', 'Calf', 'Foot'))
        for t in (0.35, 0.6, 0.85, 1.0):
            pts.append(th + t * (ca - th)); rad.append(R_THIGH)
        for t in (0.2, 0.45, 0.7, 1.0):
            pts.append(ca + t * (fo - ca)); rad.append(R_SHIN)
    pts = np.array(pts) @ Pi[:3, :3].T + Pi[:3, 3]
    return pts, np.array(rad)


def ang(v, sgn):
    """Swing angle of vectors v (pelvis frame) from straight down toward this panel's side."""
    return np.arctan2(sgn * (v @ fw), v @ dn)


def need(h, L, pts, rad, sgn):
    """The smallest swing angle a link from h of length L must have to pass outside every point within reach."""
    v = pts - h
    v2 = np.stack([v @ fw, v @ dn], 1); rho = np.linalg.norm(v2, axis=1)
    reach = (rho <= L + rad) & (rho > 1e-3)
    if not reach.any():
        return -np.inf
    a = ang(v[reach], sgn) + np.arcsin(np.clip(rad[reach] / rho[reach], 0, 1))
    return float(a.max())


Pi0 = np.linalg.inv(W0[PEL])
geo = {}
for tag, (n1, n2, sgn) in CH.items():
    h1 = (Pi0 @ W0[n1][:, 3])[:3]; h2 = (Pi0 @ W0[n2][:, 3])[:3]
    L1 = np.linalg.norm(h2 - h1); L2 = L1
    a1_0 = float(ang((h2 - h1)[None], sgn)[0])
    pts0, rad0 = local_pts(W0)
    n1_0 = need(h1, L1, pts0, rad0, sgn)
    n2_0 = need(h2, L2, pts0, rad0, sgn)
    geo[tag] = dict(h1=h1, h2=h2, L1=L1, L2=L2, a1_0=a1_0, n1_0=n1_0, n2_0=n2_0, sgn=sgn, n1=n1, n2=n2)
g0 = np.array([0, -1.0, 0])


def gamma(Wt, sgn):
    """Swing angle of world down in the pelvis frame (0 at rest)."""
    R = Wt[PEL][:3, :3] / np.linalg.norm(Wt[PEL][:3, :3], axis=0)
    d = R.T @ g0
    return float(ang(d[None], sgn)[0] - ang(dn[None], sgn)[0])


def spring(target, floor, dt, x0=0.0, v0=0.0):
    x, v = x0, v0; out = np.zeros(len(target)); w = np.sqrt(K)
    for i, tg in enumerate(target):
        for _ in range(4):
            acc = w * w * (tg - x) - 2 * ZETA * w * v
            v += acc * dt / 4; x += v * dt / 4
        if x < floor[i]:
            v = max(v, (floor[i] - x) / dt * 0.5); x = floor[i]
        out[i] = x
    return out, x, v


rep = {}
new_ch = {}
only = set(filter(None, os.environ.get('TABARD_CLIPS', '').split(',')))
for an_i, an in enumerate(doc.get('animations', [])):
    clip = an.get('name')
    if only and clip not in only:
        continue
    ts = m.clip_times(clip); T = ts[-1] if ts else 0.0
    nk = max(2, int(round(T * FPS)) + 1); times = np.linspace(0, T, nk); dt = T / max(nk - 1, 1)
    Ws = [m.world(m.sample(clip, t)) for t in times]
    res = {}
    for tag, G in geo.items():
        sgn = G['sgn']
        c1 = np.zeros(nk); c2 = np.zeros(nk); fr = np.zeros(nk)
        for i, Wt in enumerate(Ws):
            pts, rad = local_pts(Wt)
            c1[i] = max(0.0, need(G['h1'], G['L1'], pts, rad, sgn) - G['n1_0'])
            fr[i] = GRAV * gamma(Wt, sgn)
        Rax = np.cross(dn, sgn * fw)
        loop = clip in LOOPS
        for _pass in range(4):
            x0 = v0 = 0.0
            for _ in range(3 if loop else 1):
                d1, x0, v0 = spring(fr, c1, dt, x0 if loop else 0.0, v0 if loop else 0.0)
            d1 = np.maximum(lowpass(d1, loop), c1)
            # link 2: its hinge follows link 1; the points past link 1 set its floor
            for i, Wt in enumerate(Ws):
                pts, rad = local_pts(Wt)
                h2 = G['h1'] + Rot.from_rotvec(Rax * d1[i]).apply(G['h2'] - G['h1'])
                nd = need(h2, G['L2'], pts, rad, sgn)
                c2[i] = max(d1[i], nd - G['n2_0'] if np.isfinite(nd) else -np.inf, 0.0) + (MARGIN if nd - G['n2_0'] > 0 else 0)
            # the hinge between the links bends at most MAX_REL: a larger push (a heel kicked up behind) swings link 1
            over = c2 - d1 - MAX_REL
            if over.max() <= np.radians(0.5):
                break
            c1 = np.maximum(c1, lowpass(np.maximum(c1, d1 + np.maximum(over, 0) * 0.6), loop))
        x0 = v0 = 0.0
        for _ in range(3 if loop else 1):
            d2, x0, v0 = spring(d1, c2, dt, x0 if loop else 0.0, v0 if loop else 0.0)
        d2 = np.maximum(lowpass(np.maximum(d2, c2), loop), c2)
        d2 = np.minimum(d2, d1 + MAX_REL)       # what the cap leaves unmet is a brush of the hem, not a fold
        res[tag] = (d1, d2, Rax)
        rep.setdefault(clip, {})[tag] = {'link1_max_deg': round(float(np.degrees(d1.max())), 1),
                                         'link1_min_deg': round(float(np.degrees(d1.min())), 1),
                                         'link2_rel_max_deg': round(float(np.degrees((d2 - d1).max())), 1),
                                         'push_max_deg': round(float(np.degrees(max(c1.max(), c2.max()))), 1)}
    new_ch[an_i] = (times, res)
# ---- floor: the panel's vertices (weights on its chain) posed by linear blend skinning
jn = {node: k for k, node in enumerate(m.joints)}
prim = [p for p in m.primitives if p['skinned']][0]


def panel_ids(tag):
    n1, n2, _ = CH[tag]
    w = np.zeros(len(prim['positions']))
    for c in range(prim['joints'].shape[1]):
        w += np.where(np.isin(prim['joints'][:, c], [jn[n1], jn[n2]]), prim['weights'][:, c], 0)
    return np.nonzero(w > 0.3)[0]


def posed_low(Wt, ids, tag, d1, d2, Rax):
    n1, n2, _ = CH[tag]
    W = Wt.copy()
    q1 = Rot.from_rotvec(Rax * d1) * Rot.from_quat(m.rest[n1][1])
    L1 = np.eye(4); L1[:3, :3] = q1.as_matrix(); L1[:3, 3] = m.rest[n1][0]
    W[n1] = Wt[PEL] @ L1
    ax2 = Rot.from_quat(m.rest[n1][1]).as_matrix().T @ Rax
    q2 = Rot.from_rotvec(ax2 * (d2 - d1)) * Rot.from_quat(m.rest[n2][1])
    L2 = np.eye(4); L2[:3, :3] = q2.as_matrix(); L2[:3, 3] = m.rest[n2][0]
    W[n2] = W[n1] @ L2
    pal = W[m.joints] @ m.inverse_binds
    P = np.c_[prim['positions'][ids], np.ones(len(ids))]
    bl = np.einsum('vk,vkij->vij', prim['weights'][ids], pal[prim['joints'][ids]])
    return float(np.einsum('vij,vj->vi', bl, P)[:, 1].min())


fixed = {}
for an_i, (times, res) in new_ch.items():
    clip = doc['animations'][an_i].get('name')
    for tag, (d1, d2, Rax) in res.items():
        ids = panel_ids(tag)
        Ws = None
        for i, t in enumerate(times):
            if Ws is None:
                Wt = m.world(m.sample(clip, t))
            else:
                Wt = Ws
            Ws = None
            if posed_low(Wt, ids, tag, d1[i], d2[i], Rax) >= FLOOR_GAP:
                continue
            best = None
            for dd in np.radians(np.arange(-120, 151, 3)):
                c1 = d1[i] + dd
                if posed_low(Wt, ids, tag, c1, d2[i] + dd, Rax) >= FLOOR_GAP and (best is None or abs(dd) < abs(best)):
                    best = dd
            if best is None:
                best = max(np.radians(np.arange(-120, 151, 3)), key=lambda dd: posed_low(Wt, ids, tag, d1[i] + dd, d2[i] + dd, Rax))
            d1[i] += best; d2[i] += best
            fixed.setdefault(clip, {}).setdefault(tag, 0)
            fixed[clip][tag] += 1
        # a fix is a step in time: smooth the corrected stretch lightly (3 keys) and keep it at least as raised
        if clip in fixed and tag in fixed[clip]:
            k = np.array([0.25, 0.5, 0.25])
            sm1, sm2 = (np.convolve(np.r_[arr[0], arr, arr[-1]], k, 'valid') for arr in (d1, d2))
            for i, t in enumerate(times):
                if only and posed_low(m.world(m.sample(clip, t)), ids, tag, sm1[i], sm2[i], Rax) < 0:
                    continue
                d1[i], d2[i] = sm1[i], sm2[i]
for c, v in fixed.items():
    rep.setdefault(c, {})['floor_fixed_keys'] = v
# The corpse holds the final simulated cloth pose throughout Dead.
if only == {'Death', 'Dead'}:
    poses = {doc['animations'][i]['name']: res for i, (_, res) in new_ch.items()}
    for tag, (d1, d2, _) in poses['Dead'].items():
        d1[:] = poses['Death'][tag][0][-1]
        d2[:] = poses['Death'][tag][1][-1]
# write: local rotation of link 1 = R(ax, d1) * rest; link 2 = R(L1rest^T ax, d2 - d1) * rest
for an_i, (times, res) in new_ch.items():
    an = doc['animations'][an_i]
    tin = m.glb.append_accessor(times.reshape(-1, 1), 'SCALAR')
    for tag, (d1, d2, Rax) in res.items():
        n1, n2, _ = CH[tag]
        q1r = Rot.from_quat(m.rest[n1][1]); q2r = Rot.from_quat(m.rest[n2][1])
        L1 = q1r.as_matrix()
        ax2 = L1.T @ Rax
        q1 = (Rot.from_rotvec(np.outer(d1, Rax)) * q1r).as_quat()
        q2 = (Rot.from_rotvec(np.outer(d2 - d1, ax2)) * q2r).as_quat()
        for node, q in ((n1, q1), (n2, q2)):
            for k in range(1, len(q)):
                if np.dot(q[k], q[k - 1]) < 0: q[k] = -q[k]
            an['channels'] = [c for c in an['channels'] if not (c['target']['node'] == node and c['target']['path'] == 'rotation')]
            out = m.glb.append_accessor(q, 'VEC4')
            an['samplers'].append({'input': tin, 'output': out, 'interpolation': 'LINEAR'})
            an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': node, 'path': 'rotation'}})
m.glb.write(OUT)
if REP:
    json.dump(rep, open(REP, 'w'), indent=1)
worst = sorted(((v[t]['link1_max_deg'], c, t) for c, v in rep.items() for t in v if t in CH), reverse=True)[:4]
print('TABARD clips', len(rep), 'largest link-1 swings', worst, 'floor-fixed', json.dumps({c: v['floor_fixed_keys'] for c, v in rep.items() if 'floor_fixed_keys' in v})[:200])
