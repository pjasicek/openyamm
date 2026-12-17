"""Rider rig v1: the seated carry pose solved offline (numpy, no Blender), on the real skin.
Reads the bind pose, joints and weights of export/check/rider_v1_check.glb (Blender coordinates after conversion)
and the scimitar of work/rider_pose_v1.npz. Evaluates every candidate with linear blend skinning of the actual
vertices (as the engine and the grip gate do), not with capsules.
  trunk     12 degrees forward over B_Spine..B_Spine2, 12 back over B_Neck and B_Head
  right     carry search (fist near Maestro's point, blade 37+ degrees up and 11 out, convex edge forward-down,
            elbow by grid) with the scimitar fixed in the hand by the Sword socket
  fist      per long finger a grid of three hinge flexes (index first): no skin deeper than 0.3 cm into the handle
            cylinder (the gate's radius: median of the prop vertices round the palm), skin gap to the handle, wrap
            of the joint chain round the handle axis (gate formula), no overlap with the finger before; the thumb a
            grid of root rotations and two flexes, lying over the index's middle phalanx
  left      the saddle horn is a bar: a local cylinder is fitted round each grip point; grid over the grip point,
            the roll of the palm round the bar and the elbow direction (overhand, index toward the rider's middle),
            hand placed by the gate's palm-channel rule, two-bone IK; then the same finger solve round the bar
Writes work/rider_solve_v1.json: per rider bone its rotation delta d (3x3, Blender world rest frame, about its head,
relative to its parent's), applied in Blender as Q = R^T d R; and the solver's own numbers.
Usage: python3 rider_solve.py"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402
import rider_lib as RL  # noqa: E402

MAESTRO = {'elev_deg': 37.0, 'azim_out_deg': 11.0, 'fist': [-0.75, 0.15, 2.10]}
LEAN = [4.0, 4.0, 4.0]
NECK_BACK = [6.0, 6.0]
SINK_MAX = 0.003
REP = {'maestro_target': MAESTRO, 'lean_deg': LEAN, 'neck_back_deg': NECK_BACK}


def gl2bl(P):
    P = np.asarray(P, float)
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)


g = Glb(str(N / 'export' / 'check' / 'rider_v1_check.glb'))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
W0 = m.world({})
HEAD = {nm: gl2bl(W0[i][:3, 3]) for i, nm in enumerate(names)}
PAR = {nm: (names[m.parent[i]] if m.parent[i] >= 0 else None) for i, nm in enumerate(names)}
CH = {nm: [names[c] for c in g.json['nodes'][i].get('children', [])] for i, nm in enumerate(names)}
JN = [names[j] for j in m.joints]
X0 = gl2bl(np.vstack([p['positions'] for p in m.primitives if p['skinned']]))
JI = np.vstack([p['joints'] for p in m.primitives if p['skinned']])
WT = np.vstack([p['weights'] for p in m.primitives if p['skinned']])
DOM = np.array(JN)[JI[np.arange(len(JI)), WT.argmax(1)]]
D = np.load(N / 'work' / 'rider_pose_v1.npz', allow_pickle=True)
idx = cKDTree(D['co']).query(X0)[1]
piece, group = D['piece'][idx], D['group'][idx]
SV, MSW, Y_OFF = D['sword_v'], D['sword_rest'], float(D['sword_y_off'])
RIDER = group == 3


def jw(names_):
    """Per vertex the summed weight on the given joints."""
    cols = [JN.index(x) for x in names_ if x in JN]
    return (WT * np.isin(JI, cols)).sum(1)


def chain(s, f):
    if f == 0:
        ch = [f'B_{s}_Finger0']
        while True:
            kids = [c for c in CH[ch[-1]] if c.startswith(f'B_{s}_Finger0')]
            if not kids:
                break
            ch.append(kids[0])
        return ch
    return [f'B_{s}_Finger{f}', f'B_{s}_Finger{f}1', f'B_{s}_Finger{f}2']


def seg_dist(X, A, B):
    t = np.clip((X - A) @ (B - A) / max((B - A) @ (B - A), 1e-12), 0, 1)
    return np.linalg.norm(X - (A + np.outer(t, B - A)), axis=1)


def joint_pts(ch):
    P = np.array([HEAD[x] for x in ch])
    return np.vstack([P, P[-1] + (P[-1] - P[-2]) * 0.8])


def finger_radius(ch):
    P = joint_pts(ch)
    sel = np.isin(DOM, ch) & RIDER
    d = np.min([seg_dist(X0[sel], P[i], P[i + 1]) for i in range(len(P) - 1)], axis=0)
    return float(np.median(d))


# ------------------------------------------------------------------ hand frames (gate rules, bind pose)
def hand_frame(s, H=None):
    H = H or HEAD
    wr = H[f'B_{s}_Hand']
    kn = np.mean([H[f'B_{s}_Finger{i}'] for i in range(1, 5)], 0)
    h = RL.unit(kn - wr)
    a = H[f'B_{s}_Finger1'] - H[f'B_{s}_Finger4']
    span = float(np.linalg.norm(a))
    a = RL.unit(a - h * (a @ h))
    n = (1.0 if s == 'R' else -1.0) * RL.unit(np.cross(a, h))
    return wr, kn, h, a, n, span


def palm_surface(s):
    wr, kn, h, a, n, span = hand_frame(s)
    w = jw([f'B_{s}_Hand'])
    rel = X0 - kn
    plen = float(np.linalg.norm(kn - wr))
    box = (w >= 0.6) & (np.abs(rel @ a) < span / 2 + 0.005) & (rel @ h > -0.3 * plen) & (rel @ h < -0.005)
    return float(np.percentile(rel[box] @ n, 90))


PALM = {s: palm_surface(s) for s in 'LR'}
FR = {s: hand_frame(s) for s in 'LR'}
REP['palm_surface'] = {s: round(PALM[s], 4) for s in 'LR'}


# ------------------------------------------------------------------ finger solver (hand rest frame)
class Handle:
    """A held cylinder (axis point c, direction u, radius R) in the hand's rest frame; sd, when given, is the signed
    distance to the real surface (negative inside) for rest-frame points, used for sink and gap instead of R."""

    def __init__(self, c, u, R, name, sd=None):
        self.c, self.u, self.R, self.name, self.sd = c, RL.unit(u), R, name, sd

    def sink_gap(self, Xs, sC, span):
        if self.sd is not None:
            d = self.sd(Xs)
            return (-d).max(1), d.min(1)
        r, sx = self.radial(Xs)
        sink = np.where(np.abs(sx - sC) <= span / 2 + 0.02, self.R - r, -1).max(1)
        gap = np.where(np.abs(sx - sC) <= span / 2 + 0.02, r - self.R, 9).min(1)
        return sink, gap

    def radial(self, X):
        v = X - self.c
        s = v @ self.u
        return np.linalg.norm(v - s[..., None] * self.u, axis=-1), s


def lbs_chain(verts, ch, Rc, Pc):
    """Skin of the given vertices with the chain's joints at rotations Rc (nc, nb, 3, 3) and posed heads Pc
    (nc, nb, 3); every other joint stays at rest. Returns (nc, nv, 3)."""
    X = X0[verts]
    wsum = np.zeros(len(verts))
    out = None
    for b, nm in enumerate(ch):
        if nm not in JN:
            continue
        w = (WT[verts] * (JI[verts] == JN.index(nm))).sum(1)
        wsum += w
        Y = np.einsum('cij,vj->cvi', Rc[:, b], X - HEAD[nm]) + Pc[:, b, None, :]
        out = w[None, :, None] * Y if out is None else out + w[None, :, None] * Y
    return out + (1 - wsum)[None, :, None] * X[None]


def chain_from_deltas(ch, Dl):
    """Cumulative rotations and posed heads of a chain from per-joint deltas Dl (nc, nb, 3, 3), root fixed."""
    nc, nb = Dl.shape[:2]
    Rc = np.zeros((nc, nb, 3, 3))
    Pc = np.zeros((nc, nb, 3))
    Rc[:, 0] = Dl[:, 0]
    Pc[:, 0] = HEAD[ch[0]]
    for b in range(1, nb):
        Rc[:, b] = Rc[:, b - 1] @ Dl[:, b]
        Pc[:, b] = Pc[:, b - 1] + np.einsum('cij,j->ci', Rc[:, b - 1], HEAD[ch[b]] - HEAD[ch[b - 1]])
    return Rc, Pc


def chain_points(ch, Rc, Pc):
    """Joint points + the extrapolated tip (gate rule) per candidate (nc, nb+1, 3)."""
    tip = Pc[:, -1] + 0.8 * (Pc[:, -1] - Pc[:, -2])
    return np.concatenate([Pc, tip[:, None]], 1)


def wrap_deg(J, hd: Handle, n):
    e0 = RL.unit(-n - hd.u * (-n @ hd.u))
    e1 = np.cross(hd.u, e0)
    t = np.linspace(0, 1, 7)
    seg = (J[:, :-1, None, :] + (J[:, 1:, None, :] - J[:, :-1, None, :]) * t[None, None, :, None]).reshape(len(J), -1, 3)
    v = seg - hd.c
    v = v - (v @ hd.u)[..., None] * hd.u
    th = np.arctan2(v @ e1, v @ e0)
    dth = (np.diff(th, axis=1) + np.pi) % (2 * np.pi) - np.pi
    return np.abs(np.degrees(dth.sum(1)))


def capsule_gap(J1, J2):
    """Minimum distance between two joint polylines per candidate (J1 (nc, k, 3), J2 (k2, 3))."""
    t = np.linspace(0, 1, 8)
    A = (J1[:, :-1, None, :] + (J1[:, 1:, None, :] - J1[:, :-1, None, :]) * t[None, None, :, None]).reshape(len(J1), -1, 3)
    B = (J2[:-1, None, :] + (J2[1:, None, :] - J2[:-1, None, :]) * t[None, :, None]).reshape(-1, 3)
    return np.linalg.norm(A[:, :, None] - B[None, None], axis=-1).min(axis=(1, 2))


def solve_hand(s, hd: Handle, span, wrap_goal=170):
    """Fingers of hand s round the handle hd (hand rest frame). Returns ({bone: d}, report)."""
    wr, kn, h, a, n, _ = FR[s]
    sC = float((kn - hd.c) @ hd.u)
    out, rep = {}, {}
    prevJ, prev_r = None, None
    solved = {}
    g1, g2, g3 = np.arange(0, 96, 4), np.arange(0, 116, 4), np.arange(0, 96, 5)
    G3 = np.array(np.meshgrid(g1, g2, g3, indexing='ij')).reshape(3, -1).T
    for f in (1, 2, 3, 4):
        ch = chain(s, f)
        rf = finger_radius(ch)
        verts = np.where((jw(ch) > 0.1) & RIDER)[0]
        k = RL.unit(np.cross(HEAD[ch[1]] - HEAD[ch[0]], n))
        Dl = np.stack([RL.rot_many(k, np.radians(G3[:, b])) for b in range(3)], 1)
        Rc, Pc = chain_from_deltas(ch, Dl)
        Xs = lbs_chain(verts, ch, Rc, Pc)
        sink, gap = hd.sink_gap(Xs, sC, span)
        J = chain_points(ch, Rc, Pc)
        wrap = wrap_deg(J, hd, n)
        over = np.zeros(len(G3))
        if prevJ is not None:
            over = np.maximum(0, 0.85 * (rf + prev_r) - capsule_gap(J, prevJ))
        # natural coupling: the end joint follows the middle one (about two thirds), the knuckle does not lead it
        couple = 0.6 * np.abs(G3[:, 2] - 0.67 * G3[:, 1]) / 20 + 0.6 * np.maximum(0, G3[:, 0] - G3[:, 1] - 20) / 20
        cost = 3 * np.maximum(0, gap - 0.002) / 0.01 + 1.5 * np.maximum(0, wrap_goal - wrap) / 100 \
            + 0.15 * G3.std(1) / 30 + 20 * over / 0.01 + 100 * np.maximum(0, sink - SINK_MAX) / 0.01 + couple
        kbest = int(np.argmin(cost))
        th = G3[kbest]
        for b, nm in enumerate(ch):
            out[nm] = RL.rot(k, math.radians(th[b]))
        prevJ, prev_r = J[kbest], rf
        solved[f] = (J[kbest], rf, Xs[kbest], verts)
        rep[f'finger{f}'] = {'deg': th.tolist(), 'sink_cm': round(float(sink[kbest]) * 100, 2),
                             'gap_cm': round(float(gap[kbest]) * 100, 2), 'wrap_deg': round(float(wrap[kbest]), 1),
                             'overlap_cm': round(float(over[kbest]) * 100, 2), 'radius_cm': round(rf * 100, 2)}
    # thumb: root rotation grid about (h, a, n) and two flexes
    ch = chain(s, 0)
    rt = finger_radius(ch)
    verts = np.where((jw(ch) > 0.1) & RIDER)[0]
    Ji, ri, Xi_skin, _ = solved[1]
    Jm, rm_, Xm_skin, _ = solved[2]
    # target: the outer side of the index, knuckle to tip (radially out from the handle axis by
    # the two finger radii); the pad (last thumb segment) should lie on it
    vv = Ji - hd.c - np.outer((Ji - hd.c) @ hd.u, hd.u)
    tline = Ji + RL.unit(vv) * (ri + rt)
    kt0 = RL.unit(np.cross(HEAD[ch[2]] - HEAD[ch[1]], n))
    fl = np.radians(np.array(np.meshgrid(np.arange(0, 61, 10), np.arange(0, 61, 10), indexing='ij')).reshape(2, -1).T)
    tree_im = cKDTree(np.vstack([Xi_skin, Xm_skin]))
    best = None
    angs = range(-50, 51, 10)
    for ax in angs:
        for ay in angs:
            for az in angs:
                D0 = RL.rot(n, math.radians(az)) @ RL.rot(a, math.radians(ay)) @ RL.rot(h, math.radians(ax))
                kt = D0 @ kt0
                Dl = np.stack([np.repeat(D0[None], len(fl), 0), RL.rot_many(kt0, fl[:, 0]), RL.rot_many(kt0, fl[:, 1])], 1)
                Rc, Pc = chain_from_deltas(ch, Dl)
                Xs = lbs_chain(verts, ch, Rc, Pc)
                sink, gap_h = hd.sink_gap(Xs, sC, span)
                if (sink > SINK_MAX).all():
                    continue
                d_if = tree_im.query(Xs.reshape(-1, 3))[0].reshape(Xs.shape[:2])
                gap = np.minimum(gap_h, d_if.min(1))
                J = chain_points(ch, Rc, Pc)
                pad = (J[:, -2] + J[:, -1]) / 2
                tq = np.linspace(0, 1, 6)
                tpts = np.vstack([tline[i] + np.outer(tq, tline[i + 1] - tline[i]) for i in range(len(tline) - 1)])
                miss = np.linalg.norm(pad[:, None] - tpts[None], axis=-1).min(1)
                over = np.maximum(0, 0.85 * (rt + ri) - capsule_gap(J, Ji))
                cost = 3 * np.maximum(0, gap - 0.002) / 0.01 + miss / 0.02 + 20 * over / 0.01 \
                    + 100 * np.maximum(0, sink - SINK_MAX) / 0.01 + 0.012 * RL.angle_deg(D0) + 0.004 * np.degrees(fl.sum(1))
                kk = int(np.argmin(cost))
                if best is None or cost[kk] < best[0]:
                    best = (float(cost[kk]), D0, fl[kk], float(sink[kk]), float(gap[kk]), float(miss[kk]),
                            float(over[kk]), (ax, ay, az), J[kk])
    _, D0, flk, sk, gp, ms, ov, abc, Jt = best
    out[ch[0]] = D0
    out[ch[1]] = RL.rot(kt0, flk[0])
    out[ch[2]] = RL.rot(kt0, flk[1])
    rep['thumb'] = {'root_deg_h_a_n': list(abc), 'flex_deg': [round(math.degrees(x), 1) for x in flk],
                    'sink_cm': round(sk * 100, 2), 'gap_cm': round(gp * 100, 2), 'pad_miss_cm': round(ms * 100, 2),
                    'overlap_index_cm': round(ov * 100, 2), 'radius_cm': round(rt * 100, 2)}
    rep['handle'] = {'name': hd.name, 'R_cm': round(hd.R * 100, 2)}
    return out, rep


# ------------------------------------------------------------------ pose bookkeeping (Blender world rest frame)
Dc = {}


def dcum(nm):
    if nm in Dc:
        return Dc[nm]
    p = PAR[nm]
    return dcum(p) if p and p.startswith('B_') else np.eye(3)


def phead(nm):
    p = PAR[nm]
    if p is None or not p.startswith('B_'):
        return HEAD[nm].copy()
    return phead(p) + dcum(p) @ (HEAD[nm] - HEAD[p])


X_AX = np.array([1.0, 0, 0])
acc = np.eye(3)
for nm, ang in zip(('B_Spine', 'B_Spine1', 'B_Spine2'), LEAN):
    acc = acc @ RL.rot(X_AX, math.radians(ang))
    Dc[nm] = acc.copy()
for nm, ang in zip(('B_Neck', 'B_Head'), NECK_BACK):
    acc = acc @ RL.rot(X_AX, -math.radians(ang))
    Dc[nm] = acc.copy()


def arm_pose(s, wt, Dh, pole):
    ua, fa, hd = f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand'
    Sh = phead(ua)
    L1 = float(np.linalg.norm(HEAD[fa] - HEAD[ua]))
    L2 = float(np.linalg.norm(HEAD[hd] - HEAD[fa]))
    El, reach = RL.two_bone_ik(Sh, L1, L2, wt, pole)
    Dp = dcum(PAR[ua])
    D_ua = RL.swing(Dp @ RL.unit(HEAD[fa] - HEAD[ua]), El - Sh) @ Dp
    fax = RL.unit(wt - El)
    D_fa = RL.swing(D_ua @ RL.unit(HEAD[hd] - HEAD[fa]), fax) @ D_ua
    f_rest = D_fa.T @ fax
    tw = -RL.swing_twist((D_fa.T @ Dh).T, f_rest)[0]
    tau = float(np.clip(tw, -70, 70))
    D_fa = RL.rot(fax, math.radians(tau)) @ D_fa
    tw2 = -RL.swing_twist((D_fa.T @ Dh).T, f_rest)[0]
    sw2 = RL.angle_deg(RL.rot(f_rest, math.radians(-tw2)) @ (D_fa.T @ Dh))
    return {ua: D_ua, fa: D_fa, hd: Dh}, {'reach': reach, 'forearm_twist': tau, 'wrist_swing': sw2,
                                          'wrist_twist': tw2, 'elbow': El}


trunk_a, trunk_b = phead('B_Pelvis'), phead('B_Neck')
thigh = {s: (HEAD[f'B_{s}_Thigh'], HEAD[f'B_{s}_Calf']) for s in 'LR'}
head_c = phead('B_Head') + Dc['B_Head'] @ np.array([0, 0, 0.12])
wolf_tree = cKDTree(X0[group == 0])

# ------------------------------------------------------------------ right: handle (gate measure) and fist
u_sw = MSW[:3, 1] / np.linalg.norm(MSW[:3, 1])
SVw = (np.c_[SV, np.ones(len(SV))] @ MSW.T)[:, :3]
wr, kn, h, a, n, span = FR['R']
C0 = kn - h * 0.012 + n * PALM['R']
sq = (SVw - MSW[:3, 3]) @ u_sw
sC = (C0 - MSW[:3, 3]) @ u_sw
sl = np.abs(sq - sC) <= span / 2 + 0.02
c_h = SVw[sl].mean(0)
v = SVw[sl] - c_h
R_h = float(np.median(np.linalg.norm(v - np.outer(v @ u_sw, u_sw), axis=1)))
HR = Handle(c_h, u_sw, R_h, 'scimitar grip')
C = C0 + n * (R_h + 0.002)
dd = C - c_h
REP['right_channel'] = {'offset_cm': round(float(np.linalg.norm(dd - u_sw * (dd @ u_sw))) * 100, 2),
                        'angle_deg': round(math.degrees(math.acos(min(1, abs(u_sw @ a)))), 2), 'R_cm': round(R_h * 100, 2)}
fistR, repR = solve_hand('R', HR, span)
REP['fist_R'] = repR
print('FIST R', json.dumps(repR))

# ------------------------------------------------------------------ right carry search
F_, OUT, UP = np.array([0, -1.0, 0]), np.array([-1.0, 0, 0]), np.array([0, 0, 1.0])
R_sw = MSW[:3, :3] / np.linalg.norm(MSW[:3, :3], axis=0)
C_rest = MSW[:3, 3] + u_sw * Y_OFF
blade_y = np.linspace(0.35, SV[:, 1].max(), 14)
pommel_y = SV[:, 1].min()
P0 = np.array(MAESTRO['fist'])
res = []
az = math.radians(MAESTRO['azim_out_deg'])
for el in (37, 42, 47, 52):
    b = RL.unit(math.cos(math.radians(el)) * (math.cos(az) * F_ + math.sin(az) * OUT) + math.sin(math.radians(el)) * UP)
    e0 = RL.unit(np.array([0, -0.55, -0.83]) - b * (b @ np.array([0, -0.55, -0.83])))
    for roll in (-20, -10, 0, 10, 20):
        e = RL.rot(b, math.radians(roll)) @ e0
        Dh = np.column_stack([e, b, np.cross(e, b)]) @ R_sw.T
        for dx in (-0.08, -0.04, 0, 0.04, 0.08):
            for dy in (-0.15, -0.1, -0.05, 0, 0.05, 0.1, 0.15):
                for dz in (-0.12, -0.08, -0.04, 0, 0.04, 0.08, 0.12):
                    Pf = P0 + np.array([dx, dy, dz])
                    wt = Pf - Dh @ (C_rest - HEAD['B_R_Hand'])
                    Sh = phead('B_R_UpperArm')
                    for pa in range(0, 360, 45):
                        pole = RL.rot(RL.unit(wt - Sh), math.radians(pa)) @ RL.unit(np.array([-1.0, 0.4, -0.2]))
                        D3, r = arm_pose('R', wt, Dh, pole)
                        if r['reach'] > 0.995:
                            continue
                        El = r['elbow']
                        cost = r['wrist_swing'] + 2 * abs(r['wrist_twist']) + max(0, abs(r['forearm_twist']) - 45) * 0.5
                        pts = np.vstack([El + (wt - El) * t for t in np.linspace(0, 1, 6)]
                                        + [Sh + (El - Sh) * t for t in np.linspace(0.3, 1, 4)] + [Pf])
                        cost += 400 * (np.maximum(0, 0.36 - seg_dist(pts, trunk_a, trunk_b)) ** 2).sum()
                        cost += 400 * (np.maximum(0, 0.30 - seg_dist(pts, *thigh['R'])) ** 2).sum()
                        tipw = Pf[None] + np.outer(blade_y - Y_OFF, b)
                        allb = np.vstack([tipw, Pf + b * (pommel_y - Y_OFF)])
                        cost += 400 * (np.maximum(0, 0.38 - np.linalg.norm(tipw - head_c, axis=1)) ** 2).sum()
                        cost += 400 * (np.maximum(0, 0.28 - seg_dist(allb, *thigh['R'])) ** 2).sum()
                        cost += 400 * (np.maximum(0, 0.34 - seg_dist(allb, trunk_a, trunk_b)) ** 2).sum()
                        dw = float(wolf_tree.query(allb)[0].min())
                        cost += 400 * max(0, 0.08 - dw) ** 2
                        cost += 30 * float(np.linalg.norm(Pf - P0)) + 0.4 * (el - MAESTRO['elev_deg']) + 0.05 * abs(roll)
                        res.append((cost, el, roll, (dx, dy, dz), pa, r['wrist_swing'], r['wrist_twist'],
                                    r['forearm_twist'], dw))
res.sort(key=lambda t: t[0])
cost, el, roll, dP, pa, wsw, wtw, tau, dw = res[0]
b = RL.unit(math.cos(math.radians(el)) * (math.cos(az) * F_ + math.sin(az) * OUT) + math.sin(math.radians(el)) * UP)
e0 = RL.unit(np.array([0, -0.55, -0.83]) - b * (b @ np.array([0, -0.55, -0.83])))
e = RL.rot(b, math.radians(roll)) @ e0
Dh = np.column_stack([e, b, np.cross(e, b)]) @ R_sw.T
Pf = P0 + np.array(dP)
wt = Pf - Dh @ (C_rest - HEAD['B_R_Hand'])
pole = RL.rot(RL.unit(wt - phead('B_R_UpperArm')), math.radians(pa)) @ RL.unit(np.array([-1.0, 0.4, -0.2]))
D3, rr = arm_pose('R', wt, Dh, pole)
Dc.update(D3)
REP['carry_R'] = {'elev_deg': el, 'edge_roll_deg': roll, 'fist': np.round(Pf, 4).tolist(), 'pole_deg': pa,
                  'wrist_swing_deg': round(wsw, 1), 'wrist_twist_deg': round(wtw, 1),
                  'forearm_twist_deg': round(tau, 1), 'blade_to_wolf_rest': round(dw, 4),
                  'blade_dir': np.round(b, 4).tolist(), 'edge_dir': np.round(e, 4).tolist(),
                  'elbow': np.round(rr['elbow'], 4).tolist(), 'reach': round(rr['reach'], 3)}
print('CARRY R', json.dumps(REP['carry_R']))

# ------------------------------------------------------------------ skin checks for arm candidates
HJ = np.array([HEAD[nm] for nm in JN])


def dc_of(DcX, nm):
    while nm is not None and (nm.startswith('B_') or nm == 'Sword'):
        if nm in DcX:
            return DcX[nm]
        nm = PAR[nm]
    return np.eye(3)


def ph_of(DcX, nm, memo):
    if nm not in memo:
        p = PAR[nm]
        memo[nm] = HEAD[nm].copy() if p is None or not (p.startswith('B_') or p == 'Sword') else \
            ph_of(DcX, p, memo) + dc_of(DcX, p) @ (HEAD[nm] - HEAD[p])
    return memo[nm]


def skin_pose(DcX, verts):
    """LBS of the given vertices for a pose given as cumulative deltas (bones not listed follow their parent)."""
    memo = {}
    Rj = np.repeat(np.eye(3)[None], len(JN), 0)
    Pj = HJ.copy()
    for j in np.unique(JI[verts]):
        if JN[j].startswith('B_'):
            Rj[j] = dc_of(DcX, JN[j])
            Pj[j] = ph_of(DcX, JN[j], memo)
    out = np.zeros((len(verts), 3))
    for k in range(JI.shape[1]):
        j = JI[verts, k]
        out += WT[verts, k, None] * (np.einsum('vij,vj->vi', Rj[j], X0[verts] - HJ[j]) + Pj[j])
    return out


ARMISH = np.isin(DOM, [f'B_{s}_{b}' for s in 'LR' for b in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]) | \
    np.char.startswith(DOM.astype(str), 'B_L_Finger') | np.char.startswith(DOM.astype(str), 'B_R_Finger')
ALLV = np.arange(len(X0))
XT = skin_pose(Dc, ALLV)                                     # trunk lean only


def tris_of(mask):
    return TT[mask[TT].all(1)]


SK = [p for p in m.primitives if p['skinned']]
TT = np.vstack([p['triangles'] + o for p, o in zip(SK, np.cumsum([0] + [len(p['positions']) for p in SK])[:-1])])
T_TRUNK = tris_of(RIDER & (piece == 4) & ~ARMISH)
T_LEGS = tris_of(RIDER & (piece == 0))
LOWARM = {s: np.where(RIDER & (np.isin(DOM, [f'B_{s}_Forearm', f'B_{s}_Hand'])
                               | np.char.startswith(DOM.astype(str), f'B_{s}_Finger')))[0] for s in 'LR'}


def arm_inside(s, D3):
    Xa = skin_pose({**Dc, **D3}, LOWARM[s])
    wt_ = np.abs(G.winding(Xa, XT, T_TRUNK))
    wl_ = np.abs(G.winding(Xa, XT, T_LEGS))
    return int((wt_ > 0.5).sum()), int((wl_ > 0.5).sum())


REP['carry_R']['skin_inside_trunk_legs'] = arm_inside('R', D3)

# ------------------------------------------------------------------ left: grip on the saddle horn bar
bar = X0[(group == 2) & (piece == 2)]
T_BAR = tris_of((group == 2) & (piece == 2))
bins = np.arange(bar[:, 0].min(), bar[:, 0].max() + 1e-6, 0.04)
cl = np.array([bar[(bar[:, 0] >= x) & (bar[:, 0] < x + 0.08)].mean(0) for x in bins[:-1]
               if ((bar[:, 0] >= x) & (bar[:, 0] < x + 0.08)).sum() >= 4])
# centreline tangents and local radii (75th percentile of the distances across the bar within 4 cm: the coarse open
# shell has few vertices, and a PCA axis over a curved window inflates them)
tg = np.array([RL.unit(cl[min(i + 1, len(cl) - 1)] - cl[max(i - 1, 0)]) for i in range(len(cl))])
Rl = []
for c_, t_ in zip(cl, tg):
    v_ = bar[np.abs((bar - c_) @ t_) < 0.04] - c_
    Rl.append(float(np.percentile(np.linalg.norm(v_ - np.outer(v_ @ t_, t_), axis=1), 75)))
Rl = np.array(Rl)
REP['horn_centreline'] = {'points': len(cl), 'radius_cm': [round(r * 100, 2) for r in Rl]}


def bar_cyl(P):
    """The horn's local cylinder at centreline point P: (point, tangent, local radius)."""
    k = int(np.argmin(np.linalg.norm(cl - P, axis=1)))
    return cl[k], tg[k], float(Rl[k])


def left_frame(c, u, sgn, psi):
    v1 = RL.unit(np.array([0, 0, -1.0]) - u * (-u[2]))
    v2 = np.cross(u, v1)
    a_t = -u if (u[0] > 0) == (sgn > 0) else u          # index toward the rider's middle (-X) when sgn = 1
    n_t = math.cos(math.radians(psi)) * v1 + math.sin(math.radians(psi)) * v2
    h_t = np.cross(a_t, n_t)                              # left hand: h = a x n
    return np.column_stack([h_t, a_t, n_t]) @ np.column_stack([hL, aL, nL]).T, n_t


wrL, knL, hL, aL, nL, spanL = FR['L']
C0L = knL - hL * 0.012 + nL * PALM['L']
L_old = HEAD['B_L_Hand'].copy()
Z_AX = np.array([0, 0, 1.0])
BAR_SIGN = 1.0 if G.point_tri_signed(np.array([cl[len(cl) // 2] + [0, 0, 0.3]]), X0, T_BAR)[0] > 0 else -1.0
REP['horn_face_sign'] = BAR_SIGN


def bar_sd_world(P):
    return BAR_SIGN * G.point_tri_signed(P, X0, T_BAR)


TS = np.arange(0.0, 0.15, 0.002)


def surface_along(c, dirn):
    """Distance from the centreline point c to the horn surface along dirn (first sample outside)."""
    s = bar_sd_world(c[None] + np.outer(TS, dirn))
    k = np.where(s > 0)[0]
    return float(TS[k[0]]) if len(k) and s[0] < 0 else None


resL = []
for prot in (0, 8, 16):
    Dc['B_L_Clavicle'] = dcum(PAR['B_L_Clavicle']) @ RL.rot(Z_AX, -math.radians(prot))
    Sh = phead('B_L_UpperArm')
    for P in cl[(cl[:, 0] > -0.08) & (cl[:, 0] < 0.33)]:
        c, u, R0 = bar_cyl(P)
        for sgn in (1, -1):
            for psi in range(-90, 91, 15):
                DhL, n_t = left_frame(c, u, sgn, psi)
                R = surface_along(c, -n_t)                # the palm side of the horn, under the palm
                if R is None:
                    continue
                wtL = c - DhL @ (C0L + nL * (R + 0.002) - wrL)
                for pa in range(0, 360, 30):
                    pole = RL.rot(RL.unit(wtL - Sh), math.radians(pa)) @ RL.unit(np.array([1.0, 0.3, -0.3]))
                    D3l, r = arm_pose('L', wtL, DhL, pole)
                    if r['reach'] > 0.98:
                        continue
                    El = r['elbow']
                    cost = r['wrist_swing'] + 2 * abs(r['wrist_twist']) + max(0, abs(r['forearm_twist']) - 40) * 1.5
                    pts = np.vstack([El + (wtL - El) * t for t in np.linspace(0, 1, 6)]
                                    + [Sh + (El - Sh) * t for t in np.linspace(0.3, 1, 4)])
                    cost += 400 * (np.maximum(0, 0.36 - seg_dist(pts, trunk_a, trunk_b)) ** 2).sum()
                    cost += 400 * (np.maximum(0, 0.30 - seg_dist(pts, *thigh['L'])) ** 2).sum()
                    cost += 60 * float(np.linalg.norm(wtL - L_old)) + (0 if sgn > 0 else 30) + 0.3 * prot
                    cost += 40 * max(0.0, float(n_t[2]) + 0.2)
                    resL.append((cost, P, sgn, psi, pa, prot, r, (c, u, R), D3l, wtL, DhL))
resL.sort(key=lambda t: t[0])
pick, checked = None, []
for cand in resL[:120]:
    Dc['B_L_Clavicle'] = dcum(PAR['B_L_Clavicle']) @ RL.rot(Z_AX, -math.radians(cand[5]))
    ins = arm_inside('L', cand[8])
    checked.append(ins)
    if sum(ins) == 0:
        pick = cand
        break
if pick is None:
    k = int(np.argmin([sum(x) for x in checked]))
    pick = resL[k]
cost, P, sgn, psi, pa, prot, rl, (c, u, R), D3l, wtL, DhL = pick
Dc['B_L_Clavicle'] = dcum(PAR['B_L_Clavicle']) @ RL.rot(Z_AX, -math.radians(prot))
Dc.update(D3l)
REP['carry_L'] = {'grip_point': np.round(P, 4).tolist(), 'bar_R_cm': round(R * 100, 2), 'index_medial': sgn > 0,
                  'palm_roll_deg': psi, 'pole_deg': pa, 'clavicle_forward_deg': prot,
                  'wrist_swing_deg': round(rl['wrist_swing'], 1), 'wrist_twist_deg': round(rl['wrist_twist'], 1),
                  'forearm_twist_deg': round(rl['forearm_twist'], 1), 'reach': round(rl['reach'], 3),
                  'wrist_moved': round(float(np.linalg.norm(wtL - L_old)), 4), 'candidates': len(resL),
                  'skin_checked': len(checked), 'skin_inside_trunk_legs': list(checked[-1]) if pick is not None else None}
print('CARRY L', json.dumps(REP['carry_L']))
# the real bar surface as a signed-distance grid round the grip, read in the left hand's rest frame
lo, hi, step = c - 0.17, c + 0.17, 0.005
axes = [np.arange(lo[i], hi[i] + 1e-9, step) for i in range(3)]
GP = np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3)
# The horn is an open shell (boundary edges, winding about 0.8 on its axis): signed by the nearest triangle's face
# (point_tri_signed). The wolf and its small parts join as obstacles (signed by the nearest wolf vertex's normal), so
# fingers wrapping under the bar stay off the wolf.
sdv = bar_sd_world(GP)
WOLFV = np.where(np.isin(group, [0, 1]))[0]
T_W = TT[np.isin(group, [0, 1])[TT].all(1)]
vn = np.zeros_like(X0)
fn = np.cross(X0[T_W[:, 1]] - X0[T_W[:, 0]], X0[T_W[:, 2]] - X0[T_W[:, 0]])
for cc in range(3):
    np.add.at(vn, T_W[:, cc], fn)
vn = vn[WOLFV] / np.maximum(np.linalg.norm(vn[WOLFV], axis=1, keepdims=True), 1e-12)
dw, jw_ = cKDTree(X0[WOLFV]).query(GP)
sdw = np.where(np.einsum('ij,ij->i', GP - X0[WOLFV][jw_], vn[jw_]) < 0, -dw, dw)
sdv = np.minimum(sdv, sdw).reshape([len(x) for x in axes])
pwL = phead('B_L_Hand')


def bar_sd(Xs):
    Xw = (Xs - wrL) @ DhL.T + pwL
    idx_ = [(Xw[..., i] - lo[i]) / step for i in range(3)]
    return map_coordinates(sdv, [x.ravel() for x in idx_], order=1, mode='nearest').reshape(Xs.shape[:-1])


HL = Handle(DhL.T @ (c - pwL) + wrL, DhL.T @ u, R, 'saddle horn bar', sd=bar_sd)
fistL, repL = solve_hand("L", HL, spanL, wrap_goal=130)
REP['fist_L'] = repL
print('FIST L', json.dumps(repL))

# ------------------------------------------------------------------ deltas per bone
for nm, d in list(fistR.items()) + list(fistL.items()):
    Dc[nm] = dcum(PAR[nm]) @ d


def d_of(nm):
    return dcum(PAR[nm]).T @ Dc[nm] if PAR[nm] and PAR[nm].startswith('B_') else Dc[nm]


DELTA = {nm: d_of(nm).round(8).tolist() for nm in Dc}
json.dump({'deltas': DELTA, 'report': REP}, open(N / 'work' / 'rider_solve_v1.json', 'w'), indent=1, default=float)
print('SOLVED', len(DELTA), 'bones ->', N / 'work' / 'rider_solve_v1.json')
