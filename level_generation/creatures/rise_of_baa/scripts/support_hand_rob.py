#!/usr/bin/env python3
"""Close a support hand round a shaft the other hand holds (a two-handed thrust), only where it meets it, as clip keys.

The shaft: the principal axis of a prop GLB's mesh on its socket node (the main hand's attachment); with several props
(the soldier's spear and glaive on the same socket) the average of their axes. The fist: fist_solve_rob.py --virtual
--place on this hand and the shaft's radius, whose .fist.json gives the fingers' local rotations and the handle line
in the hand's local frame (handle_hand_local).

Per clip in --clips, on a time grid (every original key of the arm chain plus --fps samples):
1. reach: distance from the original hand's handle line centre to the shaft axis (the closest point within the
   shaft). Lock windows: runs of frames closer than --on m, merged across gaps shorter than --merge s; weight w = 1
   inside, a smoothstep ramp over --ramp s before and after (inside the clip).
2. target hand: the original hand turned by the smallest rotation that lays its handle line along the shaft (one
   direction along the shaft per window, as at its closest approach), then moved so the line's centre sits on the
   shaft axis at its closest point, kept within --s-range on the shaft (a stretch both props have as plain shaft:
   the glaive's head is longer than the spear's) and slid along it towards the shoulder where the wrist would be
   farther than --reach of the arm length; the grip position is smoothed over time. Grip weight g = w * (1 - let-go,
   point 5). Blend: the hand goes from the original pose to an approach pose by a = smoothstep(g / 0.5) (rotation
   slerp, position lerp); the approach pose is the locked hand backed off the shaft along its own palm normal by
   --approach m at g = 0, by none from g = --close-from up (the open palm comes onto the shaft and never passes it).
   a stops where the wrist would leave the arm's reach.
3. arm: two-bone IK (upper arm, forearm) to the blended wrist, the elbow kept in the plane of the original elbow
   (where the arm is near straight, the elbow's hinge as the forearm carries it in the clip's bent frames) and the
   forearm turning about its hinge; the hand's local rotation takes the blended orientation. Helper bones
   (<upper>_H under the clavicle, <forearm>_H under the upper arm: half-rotation joints of this rig) take half of
   their joint's change.
   Each window holds the shaft at one place: the median of the original hand's position along it over the window,
   in --s-range; the ramps in and out use their window's place (--follow: the original's place per frame).
4. fingers: from the clip's keys to the bind pose (open) by a, then to the fist by smoothstep of g over
   [--close-from, 1], only once the hand is within 3 cm of its approach pose: they open before the palm leaves the
   shaft and close after it arrives, so no fingertip sweeps through the shaft.
5. out of reach: where the locked grip, slid as far as allowed, is beyond the arm by more than --out-from m, the
   hand lets go. Per window: grips shorter than --min-hold s between let-go stretches (or one and the window's
   edge) are not taken, the let-go and the re-take blend over --out-blend s around the let-go stretches, and the
   ramps in and out keep their window edge's value. Letting go runs the approach backwards to the clip's own hand.
   Those frames are listed as reach_out_s and left out of the lock check.
6. clearance, measured on the solved pose: where the palm is off the shaft (weight max(reach cut, smoothstep of
   (--close-from - g) / 0.15), so every frame outside the windows and every let-go frame), no skin of the hand or
   fingers within --clear m of the props (points 3 mm apart on their triangles: the shaft by its widest radius
   about the axis in 2 cm steps along it, a blade or head standing off it by the nearest point) and, with the
   shaft on the back of the hand, the palm channel at least --out-clear-palm m from its axis (no shaft over the
   back of open fingers). The wrist is moved off the shaft by the shortfall, each frame its own way (from the axis
   through the palm channel, tilted to the back of the hand; off a blade, straight away from its nearest point;
   not further out where the arm is near full reach), the moves spread over +-0.025 s and smoothed, and the arm
   is solved again (--vector-spread: each move spread with its own way off, smoothed as vectors); eight rounds,
   the largest remaining weighted shortfall reported as clear_short_max_cm.
7. --nudge t0,t1,x,y,z (repeatable): a set move of the wrist over a stretch of the clip, eased in and out over
   --nudge-ramp s, before the clearance (where the hand's own place is inside a prop's head, as the soldier's left
   hand under the glaive's blade in the spear thrust).
Rotation channels of these joints in those clips get new keys on the grid (the original values where nothing moved
the arm); translation keys are not touched. Writes <out glb> and <out glb>.support.json (windows, max hand shift, grip
position range, IK reach), then reloads the output and reports the achieved distance of the handle line centre to
the shaft in the locked frames (lock_error_cm; it must be ~0).

Usage: support_hand_rob.py <body glb> <out glb> --props a.glb[,b.glb] --socket Xbase --side L --fist <fist.json>
       [--clips Attack,AttackThrust,Attack2] [--on 0.12] [--ramp 0.12] [--merge 0.1] [--approach 0.05] [--fps 60]
       [--close-from 0.6] [--reach 0.97] [--s-range lo,hi] [--max-slide 0.15] [--follow] [--shaft-r 0.03]
       [--out-from 0.01] [--min-hold 0.2] [--out-blend 0.08] [--clear 0.012] [--out-clear-palm 0.11]
       [--nudge t0,t1,x,y,z] [--nudge-ramp 0.06] [--vector-spread] [--debug]"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('out')
ap.add_argument('--props', required=True)
ap.add_argument('--socket', required=True)
ap.add_argument('--side', default='L', choices=['L', 'R'])
ap.add_argument('--fist', required=True)
ap.add_argument('--clips', default='Attack,AttackThrust,Attack2')
ap.add_argument('--on', type=float, default=0.12)
ap.add_argument('--ramp', type=float, default=0.12)
ap.add_argument('--merge', type=float, default=0.1)
ap.add_argument('--approach', type=float, default=0.05)
ap.add_argument('--s-range', default='', help='lo,hi (m) along the shaft from the socket origin (the main hand)')
ap.add_argument('--max-slide', type=float, default=0.15, help='largest reach slide along the shaft (m)')
ap.add_argument('--debug', action='store_true', help='print every changed frame: reach of target and original, slide')
ap.add_argument('--shaft-r', type=float, default=0.03, help='m: vertices within this of the axis define the shaft line')
ap.add_argument('--out-from', type=float, default=0.01, help='m: where the shaft is out of reach by more than this, the '
                'hand lets go: back to the clip\'s own hand and fingers, moved clear of the shaft')
ap.add_argument('--min-hold', type=float, default=0.2, help='s: grips shorter than this between let-go stretches (or '
                'a let-go stretch and the window edge) are not taken')
ap.add_argument('--out-blend', type=float, default=0.08, help='s: the let-go and the re-take take this long')
ap.add_argument('--clear', type=float, default=0.012, help='m: hand skin at least this far from the shaft\'s surface '
                'where the hand is not on the shaft')
ap.add_argument('--out-clear-palm', type=float, default=0.11, help='m: there, with the shaft on the back of the hand, '
                'the palm channel centre at least this far from its axis')
ap.add_argument('--nudge', action='append', default=[], help='t0,t1,x,y,z: move the wrist by (x, y, z) m (model '
                'space, Y up) from t0 to t1 s, eased in and out over --nudge-ramp s, before the clearance; repeatable')
ap.add_argument('--nudge-ramp', type=float, default=0.06, help='s: the ease of --nudge at each end')
ap.add_argument('--vector-spread', action='store_true', help='point 6: spread each move with its own way off, '
                'smoothed as vectors (for a hand passing a blade and a shaft in turn)')
ap.add_argument('--follow', action='store_true', help='the grip follows the original hand along the shaft (smoothed) '
                'instead of one place per window: the shaft slides through the front hand, as in a thrust')
ap.add_argument('--fps', type=float, default=60.0)
ap.add_argument('--close-from', type=float, default=0.6)
ap.add_argument('--reach', type=float, default=0.97, help='largest shoulder-wrist distance, as a share of '
                'the arm length; a grip farther away slides along the shaft towards the shoulder')
args = ap.parse_args()

g = Glb(args.body)
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
fist = json.loads(Path(args.fist).read_text())
FIST = {n: np.asarray(q, float) for n, q in fist['local_rotations'].items()}
Ch = np.asarray(fist['handle_hand_local']['C'], float)
Ah = np.asarray(fist['handle_hand_local']['A'], float)
HAND = next(names[m.parent[ni[n]]] for n in FIST if 'hand' in names[m.parent[ni[n]]].lower())
ROOTS = [n for n in FIST if names[m.parent[ni[n]]] == HAND]


def finger_of(name):  # fist_solve_rob.py's rule: 0 thumb, 1 index, 2 middle, 3 ring, 4 little
    low = name.lower()
    for k, word in ((0, 'thumb'), (1, 'index'), (2, 'middle')):
        if word in low:
            return k
    if re.search(r'(^|[\s_.]|hand)ring', low):
        return 3
    if re.search(r'pinky|little', low):
        return 4
    found = re.search(r'finger(\d)', low)
    return int(found.group(1)) if found and int(found.group(1)) <= 4 else None


FR = {finger_of(n): n for n in ROOTS}
LONG = [FR[k] for k in (1, 2, 3, 4) if k in FR]
NSIGN = 1.0 if args.side == 'R' else -1.0
FORE = names[m.parent[ni[HAND]]]
UPPER = names[m.parent[ni[FORE]]]
HELP = {UPPER: UPPER + '_H' if UPPER + '_H' in ni else None, FORE: FORE + '_H' if FORE + '_H' in ni else None}
print('ARM', UPPER, FORE, HAND, '| helpers', HELP, '| fist joints', len(FIST), flush=True)


def unit(v):
    return v / np.linalg.norm(v)


def rot_between(a, b):
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.999999:
        p = unit(np.cross(a, [1.0, 0, 0] if abs(a[0]) < 0.9 else [0, 1.0, 0]))
        return 2 * np.outer(p, p) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def rot_axis(axis, ang):
    a = unit(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def nrot(M):
    return M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0, keepdims=True)


def slerp_q(q0, q1, t):
    q0, q1 = np.asarray(q0, float), np.asarray(q1, float)
    if q0 @ q1 < 0:
        q1 = -q1
    d = float(np.clip(q0 @ q1, -1, 1))
    if d > 0.9995:
        q = q0 + t * (q1 - q0)
        return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - t) * th) * q0 + np.sin(t * th) * q1) / np.sin(th)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def surface_points(P, I, h=0.003):
    """Points about h m apart on the triangles I of the mesh P (a long shaft has vertices only at its ends)."""
    out = [P]
    for a, b, c in I:
        e1, e2 = P[b] - P[a], P[c] - P[a]
        n1, n2 = int(np.ceil(np.linalg.norm(e1) / h)), int(np.ceil(np.linalg.norm(e2) / h))
        A, B = np.meshgrid(np.linspace(0, 1, n1 + 1), np.linspace(0, 1, n2 + 1), indexing='ij')
        keep = A + B <= 1 + 1e-9
        out.append(P[a] + np.outer(A[keep], e1) + np.outer(B[keep], e2))
    return np.concatenate(out)


# the shaft in socket space
axes, verts = [], []
for p in args.props.split(','):
    pg = Glb(p)
    prim = pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]
    P = pg.accessor(prim['attributes']['POSITION']).astype(float)
    verts.append(surface_points(P, pg.accessor(prim['indices']).astype(int).reshape(-1, 3)))
    c = P.mean(0)
    u = np.linalg.eigh(np.cov((P - c).T))[1][:, -1]
    for _ in range(4):  # refit to the shaft alone (vertices within --shaft-r of the line): a blade or head off to one
        v = P - c       # side tilts and shifts the whole mesh's axis (the glaive's by 1-1.5 cm at the grip)
        r = np.linalg.norm(v - np.outer(v @ u, u), axis=1)
        thin = r < args.shaft_r
        if thin.sum() < 8:
            break
        c = P[thin].mean(0)
        u_new = np.linalg.eigh(np.cov((P[thin] - c).T))[1][:, -1]
        u = u_new if u_new @ u >= 0 else -u_new
    if u[np.argmax(np.abs(u))] < 0:
        u = -u
    s = (P - c) @ u
    r = np.linalg.norm((P - c) - np.outer(s, u), axis=1)
    axes.append((c, u, float(s.min()), float(s.max()), float(np.median(r[r < args.shaft_r]))))
c_s = np.mean([a[0] for a in axes], 0)
u_s = unit(np.mean([a[1] for a in axes], 0))
s_lo0 = max((a[0] - c_s) @ u_s + a[2] for a in axes)  # the stretch every prop covers (where the hand meets it)
s_hi0 = min((a[0] - c_s) @ u_s + a[3] for a in axes)
R_shaft = max(a[4] for a in axes)
# the props' surface for the clearance of point 6, from points 3 mm apart on their triangles: the round shaft (within
# --shaft-r of the axis) by its radius along the axis (2 cm bins, each the widest of itself and its neighbours),
# whatever stands off it (a blade, a spearhead's wings) by the distance to its nearest point
PV = np.concatenate(verts) - c_s
pv_s = PV @ u_s
pv_rn = np.linalg.norm(PV - np.outer(pv_s, u_s), axis=1)
core = pv_rn < args.shaft_r
r_edges = np.arange(pv_s.min(), pv_s.max() + 0.02, 0.02)
r_prof = np.zeros(len(r_edges))
np.maximum.at(r_prof, np.clip(((pv_s[core] - r_edges[0]) / 0.02).astype(int), 0, len(r_edges) - 1), pv_rn[core])
r_prof = np.maximum(r_prof, np.maximum(np.r_[r_prof[1:], 0.0], np.r_[0.0, r_prof[:-1]]))
off_tree = cKDTree(PV[~core] + c_s) if (~core).any() else None  # socket space
s_lo, s_hi = s_lo0, s_hi0
s_org = float(-c_s @ u_s)  # the socket origin (the main hand) on the axis: --s-range and reports count from it
if args.s_range:
    s_lo = max(s_lo0, s_org + float(args.s_range.split(',')[0]))
    s_hi = min(s_hi0, s_org + float(args.s_range.split(',')[1]))
print(f'SHAFT c {np.round(c_s, 4).tolist()} u {np.round(u_s, 4).tolist()} s {s_lo0:+.3f} .. {s_hi0:+.3f}, '
      f'grip range {s_lo:+.3f} .. {s_hi:+.3f}, radius {R_shaft * 100:.2f} cm', flush=True)
sock = ni[args.socket]

ARM = [UPPER, FORE, HAND] + [h for h in HELP.values() if h]
JOINTS = ARM + list(FIST)
OPEN = {n: np.asarray(m.rest[ni[n]][1], float) for n in FIST}  # the bind pose: an open hand
# the hand's skin: vertices led by the hand or a finger joint (the clearance pass, point 6)
HSET = [ni[HAND]] + [ni[n] for n in FIST]
hskin = []
for prim in m.primitives:
    if prim['skinned']:
        lead = np.asarray(m.joints)[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]]
        sel = np.isin(lead, HSET)
        if sel.any():
            hskin.append((np.c_[prim['positions'][sel], np.ones(int(sel.sum()))], prim['joints'][sel],
                          prim['weights'][sel]))


def hand_skin(Wf):
    pal = Wf[m.joints] @ m.inverse_binds
    out = []
    for Ph, J, Wt in hskin:
        acc = np.zeros((len(Ph), 3))
        for i in range(J.shape[1]):
            acc += Wt[:, i:i + 1] * np.einsum('nij,nj->ni', pal[J[:, i]], Ph)[:, :3]
        out.append(acc)
    return np.concatenate(out)


def arm_ik(W, loc, pb, Rb, n_loc, info):
    """Arm joint local rotations that put the wrist at pb (within reach) with world rotation Rb (point 3)."""
    s_, e_, h_ = (W[ni[j]][:3, 3] for j in (UPPER, FORE, HAND))
    L1, L2 = np.linalg.norm(e_ - s_), np.linalg.norm(h_ - e_)
    d_ = pb - s_
    dl = float(np.linalg.norm(d_))
    lo_, hi_ = abs(L1 - L2) + 1e-4, L1 + L2 - 1e-4
    if dl > hi_ or dl < lo_:
        info['reach_clamped_frames'] += 1
        dl = float(np.clip(dl, lo_, hi_))
    uh = unit(d_)
    # the elbow plane: the clip's own where the arm is bent, the hinge carried by the forearm where it is near
    # straight (a plane taken from a straight arm's cross product is noise and can roll the arm half a turn)
    c1 = np.cross(e_ - s_, h_ - e_)
    n1 = unit(c1)
    if n_loc is not None:
        n1s = nrot(W[ni[FORE]]) @ n_loc
        n1s = unit(n1s - unit(e_ - s_) * (n1s @ unit(e_ - s_)))
        beta = float(smooth(np.linalg.norm(c1) / (L1 * L2) / np.sin(np.radians(20))))
        n1 = unit(beta * n1 * (1.0 if n1 @ n1s >= 0 else -1.0) + (1 - beta) * n1s)
    pole = unit(np.cross(uh, n1))
    ca = (L1 * L1 + dl * dl - L2 * L2) / (2 * L1 * dl)
    sa = np.sqrt(max(0.0, 1 - ca * ca))
    e2 = s_ + uh * L1 * ca + pole * L1 * sa
    h2 = s_ + uh * dl
    # upper arm: the frame (bone direction, elbow plane normal) mapped onto the new one
    n2 = unit(n1 - uh * (n1 @ uh))
    n1f = unit(n1 - unit(e_ - s_) * (n1 @ unit(e_ - s_)))
    n2f = unit(n2 - unit(e2 - s_) * (n2 @ unit(e2 - s_)))
    F1 = np.column_stack([unit(e_ - s_), n1f, np.cross(unit(e_ - s_), n1f)])
    F2 = np.column_stack([unit(e2 - s_), n2f, np.cross(unit(e2 - s_), n2f)])
    Rsw = F2 @ F1.T
    RU = Rsw @ nrot(W[ni[UPPER]])
    # forearm: the swung forearm turned about the hinge (n2) onto the new forearm direction
    f_sw = Rsw @ unit(h_ - e_)
    ang = np.arctan2(np.cross(f_sw, unit(h2 - e2)) @ n2, f_sw @ unit(h2 - e2))
    RF = rot_axis(n2, ang) @ Rsw @ nrot(W[ni[FORE]])
    RP = nrot(W[m.parent[ni[UPPER]]])
    newloc = {UPPER: matrix_quaternion(RP.T @ RU), FORE: matrix_quaternion(RU.T @ RF),
              HAND: matrix_quaternion(RF.T @ Rb)}
    for main, helper in HELP.items():
        if helper:
            d_q = quaternion_matrix(newloc[main]) @ quaternion_matrix(loc[main]).T
            half = slerp_q(np.array([0, 0, 0, 1.0]), matrix_quaternion(d_q), 0.5)
            newloc[helper] = matrix_quaternion(quaternion_matrix(half) @ quaternion_matrix(loc[helper]))
    return newloc


def shortfall(W0, Wf):
    """Point 6 in the solved pose Wf: how far (m) the hand is short of its clearance, and the way off the shaft (from
    its axis through the palm channel, tilted to the back of the hand: a hand on the shaft backs its palm off it; off
    a blade, straight away from its nearest point)."""
    S = W0[sock]
    cw, uw = S[:3, :3] @ c_s + S[:3, 3], unit(S[:3, :3] @ u_s)
    skin = hand_skin(Wf)
    V = skin - cw
    sv_ = V @ uw
    r_ = np.linalg.norm(V - np.outer(sv_, uw), axis=1)
    on = (sv_ > r_edges[0] - 0.01) & (sv_ < r_edges[-1] + 0.01)
    rp = r_prof[np.clip(((sv_ - r_edges[0]) / 0.02).astype(int), 0, len(r_edges) - 1)]
    need = max(0.0, float((rp + args.clear - r_)[on].max())) if on.any() else 0.0
    off_need, off_away = 0.0, None
    if off_tree is not None:
        Si = np.linalg.inv(S)
        Vs = skin @ Si[:3, :3].T + Si[:3, 3]
        d, j = off_tree.query(Vs)
        i = int(np.argmin(d))
        off_need = args.clear - float(d[i])
        off_away = unit(S[:3, :3] @ (Vs[i] - off_tree.data[j[i]]))
    H = Wf[ni[HAND]]
    pc = H[:3, :3] @ Ch + H[:3, 3] - cw
    pp = pc - uw * (pc @ uw)
    fwd = unit(np.mean([Wf[ni[n]][:3, 3] for n in LONG], 0) - H[:3, 3])
    acr = Wf[ni[LONG[0]]][:3, 3] - Wf[ni[LONG[-1]]][:3, 3]
    acr = unit(acr - fwd * (acr @ fwd))
    n_p = NSIGN * np.cross(acr, fwd)  # palmar normal
    if -pp @ n_p < 0:  # the shaft on the back of the hand
        need = max(need, args.out_clear_palm - float(np.linalg.norm(pp)))
    if off_need > need:
        return off_need, off_away, "off"
    away = pp - 0.02 * n_p
    away = unit(away - uw * (away @ uw))
    return need, away, "shaft"


report = {'body': args.body, 'props': args.props, 'fist': args.fist, 'clips': {}}
new_keys = {}  # clip -> {joint: (times, quats)}
for clip in args.clips.split(','):
    an = next(a for a in doc['animations'] if a['name'] == clip)
    tmax = max(float(doc['accessors'][s_['input']]['max'][0]) for s_ in an['samplers'])
    grid = set(np.round(np.arange(0, tmax + 1e-6, 1.0 / args.fps), 6))
    for ch in an['channels']:
        if names[ch['target']['node']] in (UPPER, FORE, HAND) and ch['target']['path'] == 'rotation':
            grid |= set(np.round(g.accessor(an['samplers'][ch['sampler']]['input']).astype(float).ravel(), 6))
    T = np.array(sorted(x for x in grid if x <= tmax + 1e-6))
    poses = [m.sample(clip, float(t)) for t in T]
    Ws = [m.world(p) for p in poses]
    # the elbow's hinge in forearm axes, from the clip's frames bent more than 15 degrees (see the IK)
    nl = []
    for W in Ws:
        s0, e0, h0 = (W[ni[j]][:3, 3] for j in (UPPER, FORE, HAND))
        c0 = np.cross(e0 - s0, h0 - e0)
        if np.linalg.norm(c0) > np.sin(np.radians(15)) * np.linalg.norm(e0 - s0) * np.linalg.norm(h0 - e0):
            nl.append(nrot(W[ni[FORE]]).T @ unit(c0))
    n_loc = unit(np.mean(nl, 0)) if nl else None
    dist, s_orig = [], []
    for W in Ws:
        S = W[sock]
        cw, uw = S[:3, :3] @ c_s + S[:3, 3], unit(S[:3, :3] @ u_s)
        H = W[ni[HAND]]
        cp = H[:3, :3] @ Ch + H[:3, 3]
        s_orig.append(float((cp - cw) @ uw))
        sv = float(np.clip(s_orig[-1], s_lo0, s_hi0))
        dist.append(float(np.linalg.norm(cp - (cw + uw * sv))))
    dist = np.array(dist)
    near = dist < args.on
    runs, k = [], 0
    while k < len(T):
        if near[k]:
            j = k
            while j + 1 < len(T) and near[j + 1]:
                j += 1
            runs.append([T[k], T[j]])
            k = j + 1
        else:
            k += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < args.merge:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    w = np.zeros(len(T))
    win_of = np.full(len(T), -1)
    for j, (a, b) in enumerate(merged):
        wj = np.where((T >= a) & (T <= b), 1.0, np.where(T < a, smooth(1 - (a - T) / args.ramp),
                                                         smooth(1 - (T - b) / args.ramp)))
        win_of = np.where(wj > w, j, win_of)
        w = np.maximum(w, wj)
    # one grip position per window (the hand holds the shaft at one place): the original's median, in range
    s_win = [float(np.clip(np.median([s_orig[k] for k in range(len(T)) if a <= T[k] <= b]), s_lo, s_hi))
             for a, b in merged]
    info = {'windows_s': [[round(float(a), 3), round(float(b), 3)] for a, b in merged],
            'grip_from_main_hand_m': [round(x - s_org, 3) for x in s_win], 'hand_shift_max_cm': 0.0,
            'reach_clamped_frames': 0, 'min_dist_cm': round(float(dist.min()) * 100, 1)}
    # which way along the shaft the hand's handle line points (the thumb's end): one per window, as at its closest
    # approach (chosen per frame it flips where the clip's hand turns across the shaft: a half turn in one frame)
    sgn_win = []
    for j in range(len(merged)):
        k0 = min((k for k in range(len(T)) if win_of[k] == j and w[k] > 0), key=lambda k: dist[k])
        S0 = Ws[k0][sock]
        sgn_win.append(1.0 if unit(Ws[k0][ni[HAND]][:3, :3] @ Ah) @ unit(S0[:3, :3] @ u_s) >= 0 else -1.0)
    # pass 1: the locked grip per frame, slid along the shaft only where the arm could not reach the window's grip
    tgt = {}
    for k, W in enumerate(Ws):
        if w[k] <= 0:
            continue
        S = W[sock]
        cw, uw = S[:3, :3] @ c_s + S[:3, 3], unit(S[:3, :3] @ u_s)
        H = W[ni[HAND]]
        Rh = nrot(H)
        sc = np.linalg.norm(H[:3, :3], axis=0)
        a_w = unit(H[:3, :3] @ Ah)
        Rt = rot_between(a_w, uw * sgn_win[win_of[k]]) @ Rh
        sv = float(np.clip(s_orig[k], s_lo, s_hi)) if args.follow else s_win[win_of[k]]
        pt = cw + uw * sv - (Rt * sc[None, :]) @ Ch
        s_ = W[ni[UPPER]][:3, 3]
        L1 = np.linalg.norm(W[ni[FORE]][:3, 3] - s_)
        L2 = np.linalg.norm(H[:3, 3] - W[ni[FORE]][:3, 3])
        rmax = min(max(args.reach * (L1 + L2), float(np.linalg.norm(H[:3, 3] - s_))), L1 + L2 - 1e-3)
        b_, c_ = uw @ (pt - s_), (pt - s_) @ (pt - s_) - rmax * rmax
        slide = None  # only the locked frames are tested for reach; the ramps take their nearest locked frame's
        if w[k] >= 1.0 - 1e-9:
            slide = 0.0
            if c_ > 0 and b_ * b_ - c_ >= 0:  # the nearest slide along the shaft that brings the wrist within reach
                roots = (-b_ - np.sqrt(b_ * b_ - c_), -b_ + np.sqrt(b_ * b_ - c_))
                slide = min(roots, key=abs)
            elif c_ > 0:
                slide = -b_  # the closest the shaft line comes
            slide = float(np.clip(slide, -args.max_slide, args.max_slide))
        if args.debug:
            print(f'  {clip} {T[k]:.3f} w {w[k]:.2f} s {sv:+.3f} reach target {np.linalg.norm(pt - s_) / (L1 + L2):.3f} '
                  f'orig {np.linalg.norm(H[:3, 3] - s_) / (L1 + L2):.3f} dist {dist[k] * 100:.1f} slide {slide} '
                  f'after {np.linalg.norm(pt + uw * (slide or 0.0) - s_) / (L1 + L2):.3f} '
                  f'line {np.linalg.norm((pt - s_) - uw * (uw @ (pt - s_))) / (L1 + L2):.3f}')
        tgt[k] = [Rt, sv, cw, uw, sc, slide]
    ks = sorted(tgt)
    locked = [k for k in ks if tgt[k][5] is not None]
    for k in ks:
        if tgt[k][5] is None:
            same = [j for j in locked if win_of[j] == win_of[k]]
            tgt[k][5] = tgt[min(same, key=lambda j: abs(j - k))][5] if same else 0.0
        tgt[k][1] = float(np.clip(tgt[k][1] + tgt[k][5], s_lo, s_hi))
    runs_k, cur = [], []
    for k in ks:  # contiguous runs of frames; the grip position smoothed in each (5-sample average, ends held)
        if cur and k != cur[-1] + 1:
            runs_k.append(cur)
            cur = []
        cur.append(k)
    if cur:
        runs_k.append(cur)
    for run in runs_k:
        sl = np.array([tgt[k][1] for k in run])
        sl = np.convolve(np.pad(sl, 2, mode='edge'), np.ones(5) / 5, mode='valid')
        for k, v in zip(run, sl):
            tgt[k][1] = float(v)
    if ks:
        info['grip_from_main_hand_range_m'] = [round(min(tgt[k][1] for k in ks) - s_org, 3),
                                               round(max(tgt[k][1] for k in ks) - s_org, 3)]
        info['reach_slide_max_cm'] = round(max(abs(tgt[k][5]) for k in ks) * 100, 1)
    short_raw = np.zeros(len(T))  # how far the locked wrist target lies beyond the arm's reach, per frame
    for k in ks:
        Rt, sv, cw, uw, sc, _ = tgt[k]
        W = Ws[k]
        s_ = W[ni[UPPER]][:3, 3]
        pt = cw + uw * sv - (Rt * sc[None, :]) @ Ch
        L1 = np.linalg.norm(W[ni[FORE]][:3, 3] - s_)
        L2 = np.linalg.norm(W[ni[HAND]][:3, 3] - W[ni[FORE]][:3, 3])
        short_raw[k] = max(0.0, float(np.linalg.norm(pt - s_)) - 0.995 * (L1 + L2))
    # let go where the locked grip is out of reach: per window, its locked frames flagged, holds between flags (or
    # a flag and the window's edge) shorter than --min-hold filled (no brief re-grabs), then blended over
    # --out-blend s before and after (all let go where flagged; never a snap in one frame); a ramp in or out keeps
    # its window edge's value (a window let go everywhere never reaches for the shaft)
    locked = w >= 1.0 - 1e-9
    flag = locked & (short_raw > args.out_from)
    rel = np.zeros(len(T))
    for wi in sorted(set(win_of[w > 0].tolist())):
        lk = np.where(locked & (win_of == wi))[0]
        if len(lk) == 0 or not flag[lk].any():
            continue
        runs, cur = [], [lk[0]]
        for k in lk[1:]:
            if flag[k] == flag[cur[-1]]:
                cur.append(k)
            else:
                runs.append(cur)
                cur = [k]
        runs.append(cur)
        for run in runs:
            if not flag[run[0]] and T[run[-1]] - T[run[0]] < args.min_hold:
                flag[run] = True
        fk = lk[flag[lk]]
        for k in lk:
            rel[k] = float(smooth(1 - np.min(np.abs(T[fk] - T[k])) / args.out_blend))
        for k in np.where((win_of == wi) & (w > 0) & ~locked)[0]:
            rel[k] = rel[lk[0]] if k < lk[0] else rel[lk[-1]]
    keys = {n: [] for n in JOINTS}
    reach_out = []  # locked frames whose shaft is beyond the arm's reach: palm towards it, fingers opening
    locs, pbs, Rbs, clw = [], [], [], np.ones(len(T))  # per frame, for the clearance pass
    for k, (t, pose, W) in enumerate(zip(T, poses, Ws)):
        loc = {n: np.asarray(pose.get(ni[n], m.rest[ni[n]])[1], float) for n in JOINTS}
        locs.append(loc)
        if w[k] <= 0:
            pbs.append(W[ni[HAND]][:3, 3])
            Rbs.append(nrot(W[ni[HAND]]))
            for n in JOINTS:
                keys[n].append(loc[n])
            continue
        Rt, sv, cw, uw, sc, _ = tgt[k]
        H = W[ni[HAND]]
        Rh = nrot(H)
        pt = cw + uw * sv - (Rt * sc[None, :]) @ Ch
        bo = float(rel[k])  # how far the hand has let go of the shaft (out of reach)
        w_e = float(w[k] * (1 - bo))  # the grip's weight: the window's ramps and the let-go both run the approach
        a_ = float(smooth(w_e / 0.5))
        kn = np.mean([W[ni[n]][:3, 3] for n in LONG], 0)
        fwd = unit(kn - H[:3, 3])
        acr = W[ni[LONG[0]]][:3, 3] - W[ni[LONG[-1]]][:3, 3]
        acr = unit(acr - fwd * (acr @ fwd))
        n_t = Rt @ Rh.T @ (NSIGN * np.cross(acr, fwd))  # the target hand's palmar normal (towards the shaft)
        s_ = W[ni[UPPER]][:3, 3]
        e_ = W[ni[FORE]][:3, 3]
        h_ = H[:3, 3]
        L1, L2 = np.linalg.norm(e_ - s_), np.linalg.norm(h_ - e_)
        # the approach pose: the palm backed off the shaft along its normal, all the way back at w_e 0, on the
        # shaft from --close-from up, where the fingers close (they open before the palm leaves, close after it
        # arrives: no fingertip sweeps through the shaft)
        Q = pt - n_t * args.approach * float(smooth(1 - w_e / args.close_from))
        P0 = h_  # the pose the grip blends from: the clip's own hand
        wr = 1.0  # the fingers close only as the hand arrives
        if a_ > 0 and w_e < 1.0 - 1e-9:  # the blend goes only as far as the arm reaches: a hand stopped short of an
            dq = Q - P0                    # out-of-reach target, its fingers closing, would sweep them through it
            qa, qb = float(dq @ dq), 2 * float((P0 - s_) @ dq)
            qc = float((P0 - s_) @ (P0 - s_)) - (0.995 * (L1 + L2)) ** 2
            disc = qb * qb - 4 * qa * qc
            if qa > 1e-12 and disc >= 0:
                a_max = (-qb + np.sqrt(disc)) / (2 * qa)
                if a_max < a_:
                    a_r = float(np.clip(a_max, 0.0, a_))
                    wr = float(smooth(1 - (a_ - a_r) * np.sqrt(qa) / 0.03))
                    info['ramp_reach_cut_frames'] = info.get('ramp_reach_cut_frames', 0) + 1
                    a_ = a_r
        Rb = quaternion_matrix(slerp_q(matrix_quaternion(Rh), matrix_quaternion(Rt), a_))
        pb = (1 - a_) * P0 + a_ * Q
        wfk = float(smooth((w_e - args.close_from) / (1 - args.close_from))) * wr
        if w[k] >= 1.0 - 1e-9 and (short_raw[k] > 0.005 or bo > 0.02):
            reach_out.append(k)
        if args.debug and bo > 0:
            print(f'  out t {t:.3f} short {short_raw[k] * 100:.1f} cm let go {bo:.2f}', flush=True)
        pbs.append(pb)
        Rbs.append(Rb)
        clw[k] = max(1.0 - wr, float(smooth((args.close_from - w_e) / 0.15)))  # the palm off the shaft (point 6)
        newloc = arm_ik(W, loc, pb, Rb, n_loc, info)
        for n in FIST:  # the fingers open (bind pose) as the hand comes in, then close round the shaft
            newloc[n] = slerp_q(slerp_q(loc[n], OPEN[n], a_), FIST[n], wfk)
        for n in JOINTS:
            q_ = np.asarray(newloc.get(n, loc[n]), float)
            keys[n].append(q_ / np.linalg.norm(q_))
    # clearance (point 6): measured on the solved poses, the wrist moved off the shaft by the shortfall (each frame
    # its own way off), spread over +-0.025 s (tapered) and smoothed, the arm solved again; the reach limit and the
    # hand's turn leave one round short of the mark, so the shortfalls add up over eight rounds
    # --nudge: a set move of the wrist over a stretch of the clip, eased in and out, the arm solved for it; the
    # clearance then starts from it
    for spec in args.nudge:
        t0, t1, x, y, z = (float(v_) for v_ in spec.split(','))
        for k in range(len(T)):
            f = 1.0 if t0 <= T[k] <= t1 else float(smooth(1 - min(abs(T[k] - t0), abs(T[k] - t1)) / args.nudge_ramp))
            if f <= 0:
                continue
            pbs[k] = pbs[k] + f * np.array([x, y, z])
            newloc = arm_ik(Ws[k], locs[k], pbs[k], Rbs[k], n_loc, {'reach_clamped_frames': 0})
            for n in ARM:
                keys[n][k] = newloc[n] / np.linalg.norm(newloc[n])
            if w[k] <= 0:
                clw[k] = 1.0
    push, acc = np.zeros((len(T), 3)), np.zeros(len(T))
    gate_k = smooth(clw / 0.2)  # no move where the hand is on the shaft
    short_left = np.zeros(len(T))
    away = np.zeros((len(T), 3))
    base = {n: [np.array(q_) for q_ in keys[n]] for n in ARM}
    hw = max(1, int(round(0.025 * args.fps)))
    nblur = max(1, int(round(args.fps / 60.0)) ** 2)  # the smoothing: about 12 ms (one 1-2-1 pass at 60 fps)
    for rnd in range(9):
        raw = np.zeros(len(T))
        for k in range(len(T)):
            if clw[k] <= 0:
                continue
            pose2 = dict(poses[k])
            for n in JOINTS:
                tr = pose2.get(ni[n], m.rest[ni[n]])
                pose2[ni[n]] = [tr[0], np.asarray(keys[n][k], float), tr[2]]
            need, d, term = shortfall(Ws[k], m.world(pose2))
            if rnd == 0:  # the way off, from the pose before any move (a moved hand keeps it)
                s_ = Ws[k][ni[UPPER]][:3, 3]
                u_r = unit(pbs[k] - s_)
                L = np.linalg.norm(Ws[k][ni[FORE]][:3, 3] - s_) + np.linalg.norm(Ws[k][ni[HAND]][:3, 3] -
                                                                                Ws[k][ni[FORE]][:3, 3])
                if np.linalg.norm(pbs[k] - s_) > 0.9 * L and d @ u_r > 0:  # near full reach: no further out
                    d = unit(d - u_r * (d @ u_r))
                away[k] = d
            raw[k] = need * clw[k]
            short_left[k] = raw[k]
            if args.debug and raw[k] > 0.002:
                print(f'  clear r{rnd} t {T[k]:.3f} w {clw[k]:.2f} {term} short {raw[k] * 100:.1f} cm push '
                      f'{np.linalg.norm(push[k]) * 100:.1f}', flush=True)
        if rnd == 8 or not raw.any():
            break
        acc = acc + raw
        if args.vector_spread:  # each frame the largest tapered move near it with that frame's way off, smoothed as
            spread = np.zeros((len(T), 3))  # vectors (where the way off turns, as from a shaft to a blade)
            for k in range(len(T)):
                js = np.arange(max(0, k - hw), min(len(T), k + hw + 1))
                tap = acc[js] * (1 - np.abs(js - k) / (hw + 1))
                spread[k] = away[js[int(np.argmax(tap))]] * float(tap.max())
            for _ in range(nblur):
                sm = np.pad(spread, ((1, 1), (0, 0)), mode='edge')
                spread = 0.25 * sm[:-2] + 0.5 * sm[1:-1] + 0.25 * sm[2:]
            push = spread * gate_k[:, None]
        else:
            spread = np.array([max(acc[j] * (1 - abs(j - k) / (hw + 1)) for j in range(max(0, k - hw),
                                                                                      min(len(T), k + hw + 1)))
                               for k in range(len(T))])
            for _ in range(nblur):
                sm = np.pad(spread, 1, mode='edge')
                spread = 0.25 * sm[:-2] + 0.5 * sm[1:-1] + 0.25 * sm[2:]
            push = away * (spread * gate_k)[:, None]
        for k in range(len(T)):
            if np.linalg.norm(push[k]) < 1e-5:
                for n in ARM:
                    keys[n][k] = base[n][k]
                continue
            newloc = arm_ik(Ws[k], locs[k], pbs[k] + push[k], Rbs[k], n_loc, {'reach_clamped_frames': 0})
            for n in ARM:
                keys[n][k] = newloc[n] / np.linalg.norm(newloc[n])
    info['clear_push_max_cm'] = round(float(np.linalg.norm(push, axis=1).max()) * 100, 1)
    info['clear_short_max_cm'] = round(float(short_left.max()) * 100, 2)
    info['clear_short_s'] = [round(float(T[k]), 3) for k in np.where(short_left > 0.002)[0]]
    for k in range(len(T)):
        if w[k] > 0 or np.linalg.norm(push[k]) > 0:
            info['hand_shift_max_cm'] = max(info['hand_shift_max_cm'], round(float(np.linalg.norm(
                pbs[k] + push[k] - Ws[k][ni[HAND]][:3, 3])) * 100, 2))
    out_iv = []
    for k in reach_out:  # as time intervals (one grid step apart = one interval)
        if out_iv and k == out_iv[-1][2] + 1:
            out_iv[-1][1], out_iv[-1][2] = float(T[k]), k
        else:
            out_iv.append([float(T[k]), float(T[k]), k])
    info['reach_out_s'] = [[round(a, 3), round(b, 3)] for a, b, _ in out_iv]
    for n in JOINTS:  # one hemisphere along time
        Q = np.array(keys[n])
        for k in range(1, len(Q)):
            if Q[k] @ Q[k - 1] < 0:
                Q[k] = -Q[k]
        keys[n] = Q
    new_keys[clip] = (T, keys)
    report['clips'][clip] = info
    print(clip, info, flush=True)

# write: every rotation channel of these joints in these clips gets the grid keys (a channel added where missing)
for clip, (T, keys) in new_keys.items():
    an = next(a for a in doc['animations'] if a['name'] == clip)
    t_acc = g.append_accessor(T.astype(np.float32).reshape(-1, 1), 'SCALAR')
    have = {}
    for ch in an['channels']:
        if ch['target']['path'] == 'rotation':
            have[names[ch['target']['node']]] = ch
    for n in JOINTS:
        o_acc = g.append_accessor(np.asarray(keys[n], np.float32), 'VEC4')
        an['samplers'].append({'input': t_acc, 'output': o_acc, 'interpolation': 'LINEAR'})
        if n in have:
            have[n]['sampler'] = len(an['samplers']) - 1
        else:
            an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': ni[n], 'path': 'rotation'}})
g.write(args.out)
# check: the written clips, sampled half-way between grid keys too, hold the handle line centre on the shaft
m2 = Model(Glb(args.out))
for clip, (T, keys) in new_keys.items():
    win = report['clips'][clip]['windows_s']
    err = []
    for t in np.unique(np.concatenate([T, (T[1:] + T[:-1]) / 2])):
        if not any(a - 1e-6 <= t <= b + 1e-6 for a, b in win):
            continue
        if any(a - 0.02 <= t <= b + 0.02 for a, b in report['clips'][clip]['reach_out_s']):
            continue  # the shaft beyond reach there: the hand is not on it
        W = m2.world(m2.sample(clip, float(t)))
        S, H = W[sock], W[ni[HAND]]
        cw, uw = S[:3, :3] @ c_s + S[:3, 3], unit(S[:3, :3] @ u_s)
        v = H[:3, :3] @ Ch + H[:3, 3] - cw
        err.append(float(np.linalg.norm(v - uw * (v @ uw))))
    report['clips'][clip]['lock_error_cm'] = round(max(err) * 100, 2) if err else None
    print(clip, 'lock_error_cm', report['clips'][clip]['lock_error_cm'], flush=True)
Path(args.out + '.support.json').write_text(json.dumps(report, indent=1, default=float))
print('WROTE', args.out)
