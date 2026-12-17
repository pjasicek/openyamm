#!/usr/bin/env python3
"""Grip audit gate (grip lane, 2026-12-11): is a held prop's handle inside a closed fist, on every clip at 48 fps?
Works on any rig (Bip01 R ..., Bip02 R ..., B_R_..., ..._R, RightHand...) and on both prop kinds: a prop GLB attached
to a body node (--prop/--node, as the bindings attach it) or prop geometry skinned into the body (--handle-joints,
e.g. the devil's Whip_Grip). LOD0 / main meshes only. Measures follow L2's grip_gate_dv.py (which fails the devil r5
and passes r6), with the palm channel built from the hand itself instead of a solved json, and every distance taken
between densely sampled surfaces (low-poly hands and props have too few vertices for vertex-to-vertex tests):

  surfaces    hand skin (hand bone and finger chains of the side) and the handle: triangle samples (barycentric, about
              one per 0.4 cm square on props) plus the mesh vertices, posed per frame.
  hand frame  wrist = hand joint, kn = centroid of the finger root joints, h = wrist -> kn, a = ulnar-most -> index
              root (orthogonal to h), n = palmar normal (handedness rule; the distal finger skin's side is printed).
  channel     L2's rule: the line along a through C = kn - 1.2 cm h + n (palm surface + R + 2 mm). The palm surface
              is measured once in the bind pose (open hand): 90th percentile height along n of the skin held by the
              hand bone (weight >= 0.6) within the palm width, from the knuckle line back 0.3 palm lengths.
  handle      prop samples in a slab of the prop's main axis around C's projection (palm width + 2 cm); per frame its
              own axis (PCA), centre, radius R (median radius of its mesh vertices, the polygon's circumradius as
              L2 measures it; on a shaft with no vertices there, the 75th percentile of the samples).
  offset      distance from C to the handle axis (cm) and the axis angle to a (deg).
  depth       L2's back test: per handle sample within the palm width, its dorsal height (-n) minus the highest dorsal
              skin (hand and proximal phalanges) within 2.5 cm in the (h, a) plane, or outside the hand's footprint
              the back's low level. > 0 means the handle sits above the back of the hand.
  wrap        per finger: the net angle its joint chain (root .. tip extrapolated 0.8 x the last bone) turns round the
              handle axis (a closed finger runs from the knuckle side round to the palm side), and its gap, the
              distance of its skin to the sampled handle surface. Thumb: its gap to the handle or, over the index,
              to the index/middle skin.
  sink        deepest finger skin inside the handle's cylinder (R), within the palm width (L2's sink), cm.
  front       front cover (lane F1, 2026-12-12): % of bins (0.5 cm along the axis between the outer finger roots x 10
              bins over 40-140 deg round the handle, the side away from the palm) holding long-finger skin within
              R-0.3 .. R+2.5 cm. A loose hook that touches the handle with its tips leaves the front open.
  tip         per finger, the angle of the extrapolated fingertip round the handle (reported; --min-tip 0).
  string      with --string-joints (lane F1, 2026-12-12): nearest distance from the bowstring (body skin on those
              joints, edges sampled every ~3 mm) to the hand's skin and the wrist skin by it, cm; fails below
              --min-string-clear (0.5). The gorgon's string ran through the heel of the bow hand at the Attack contact.
FAIL rules (one frame is enough): offset > --max-offset cm or angle > --max-angle deg; depth > --max-depth cm;
a finger (index..ring) gap > --max-gap, little gap > --max-gap-little; wrap index..ring < --min-cover deg; thumb
gap > --max-thumb-gap; sink > --max-sink; front cover < --min-front-cover; no handle samples near the palm
(no_handle). A frame where the attach node is scaled below 5 % of its rest scale (a zero-scale key hides the prop: the outlaw's daggers outside attacks) is
recorded as prop_hidden and not measured.
Calibration (grip_audit/validate/, work/calibrate.sh): known bad devil r5 (offset 7.3 cm, back +3.1, sink 2.2),
titan before its fix (offset 6.4, back +3.4, thumb 4.6), plague zombie before its fix (ring wrap 82, index 107);
known good devil r6, titan and plague zombie installed, mm6_bar1's solved fist (offset <= 0.5 cm, back <= -2.6 cm,
wraps index..ring >= 112 deg, thumb <= 0.62 cm). --min-cover 100 sits between the bad ring 82 and the good 112.
The little finger's wrap is reported, not gated (devil r6: 8 deg).
--min-front-cover 35 (lane F1 2026-12-12, Standing): loose brute goblin hook 32.6 and swordsman before 29.3 fail;
mm6_bar1 47.0, crusader 85.4, titan 50.0, skeleton 43.6, fallen angel 38.1, plague zombie 36.9, recruit 60.8 pass;
devil 31.4 and soldier spear 30.7 fail (queued for a fist solve in lane F1). Fixes after: swordsman 52.7.

Usage: grip_audit_gate.py <body glb> --side R|L (--prop <glb> --node <name> | --handle-joints <regex>)
       [--axis-hint x,y,z] [--fps 48] [--clips A,B] [--json out.json]
Exit 0 on PASS, 1 on FAIL, 2 when the hand has no usable finger chains."""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('--side', default='R', choices=['R', 'L'])
ap.add_argument('--prop')
ap.add_argument('--node')
ap.add_argument('--handle-joints')
ap.add_argument('--axis-hint')
ap.add_argument('--fps', type=float, default=48.0)
ap.add_argument('--clips')
ap.add_argument('--json')
ap.add_argument('--max-offset', type=float, default=2.0)
ap.add_argument('--max-angle', type=float, default=40.0)
ap.add_argument('--max-depth', type=float, default=0.0)
ap.add_argument('--max-gap', type=float, default=0.6)
ap.add_argument('--max-gap-little', type=float, default=1.0)
ap.add_argument('--min-cover', type=float, default=100.0)
ap.add_argument('--max-thumb-gap', type=float, default=0.8)
ap.add_argument('--max-sink', type=float, default=0.8)
ap.add_argument('--min-tip', type=float, default=0.0)
ap.add_argument('--min-front-cover', type=float, default=35.0)
ap.add_argument('--string-joints', help='regex of the joints that carry a bowstring in the body skin (the gorgon: '
                '^String); measures the string-to-hand clearance on every frame')
ap.add_argument('--min-string-clear', type=float, default=0.5, help='cm, with --string-joints')
args = ap.parse_args()

FINGERS = ('thumb', 'index', 'middle', 'ring', 'little')
LONG = ('index', 'middle', 'ring', 'little')
BARY = np.array([[1 / 3, 1 / 3, 1 / 3], [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3],
                 [0.5, 0.5, 0.0], [0.0, 0.5, 0.5], [0.5, 0.0, 0.5]])


def side_of(name):
    if re.search(r'(^|[\s_.])R([\s_.]|$)', name) or re.match(r'right', name, re.I):
        return 'R'
    if re.search(r'(^|[\s_.])L([\s_.]|$)', name) or re.match(r'left', name, re.I):
        return 'L'
    return None


def finger_of(name):
    low = name.lower()
    if 'thumb' in low:
        return 'thumb'
    if 'index' in low:
        return 'index'
    if 'middle' in low:
        return 'middle'
    if re.search(r'(^|[\s_.]|hand)ring', low):
        return 'ring'
    if re.search(r'pinky|little', low):
        return 'little'
    found = re.search(r'finger(\d)', low)
    if found:
        return {0: 'thumb', 1: 'index', 2: 'middle', 3: 'ring', 4: 'little'}.get(int(found.group(1)))
    return None


def unit(v):
    return v / np.linalg.norm(v)


g = Glb(args.body)
m = Model(g)
nodes = g.json['nodes']
names = [n.get('name', f'#{i}') for i, n in enumerate(nodes)]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
jidx = {j: k for k, j in enumerate(m.joints)}

prims = [p for p in m.primitives if p['skinned']]
dom_all = [p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)] for p in prims]
dom_count = np.bincount(np.concatenate(dom_all), minlength=len(jn))


def subtree(node):
    out, st = [], [node]
    while st:
        x = st.pop()
        out.append(x)
        st.extend(nodes[x].get('children', []))
    return out


fj = {k: finger_of(names[j]) for k, j in enumerate(m.joints) if side_of(names[j]) == args.side and finger_of(names[j])}
roots = {}
for k, f in fj.items():
    j = m.joints[k]
    par = m.parent[j]
    if par in jidx and fj.get(jidx[par]) == f:
        continue
    w = sum(dom_count[jidx[x]] for x in subtree(j) if x in jidx and fj.get(jidx[x]) == f)
    if f not in roots or w > roots[f][1]:
        roots[f] = (j, w)
roots = {f: v[0] for f, v in roots.items() if v[1] > 0}
long_present = [f for f in LONG if f in roots]
if 'index' not in roots or len(long_present) < 2:
    print('NOFINGERS', args.side, 'finger roots found:', {f: names[j] for f, j in roots.items()})
    if args.json:
        Path(args.json).write_text(json.dumps({'body': args.body, 'error': 'no finger roots', 'roots': {
            f: names[j] for f, j in roots.items()}}, indent=1))
    sys.exit(2)
ulnar = long_present[-1]
hand = m.parent[roots['middle' if 'middle' in roots else 'index']]
fclass = {jidx[x]: f for f, r in roots.items() for x in subtree(r) if x in jidx}
hand_k = jidx[hand]
proximal_k = {jidx[roots[f]] for f in long_present}
chains = {}
for f, r in roots.items():
    ch = [r]
    while True:
        kids = [x for x in nodes[ch[-1]].get('children', []) if x in jidx and fclass.get(jidx[x]) == f]
        if not kids:
            break
        ch.append(max(kids, key=lambda x: sum(dom_count[jidx[y]] for y in subtree(x) if y in jidx)))
    chains[f] = ch
print('HAND', names[hand], '| roots', {f: names[j] for f, j in roots.items()}, '| ulnar', ulnar)

# hand-region vertices (and skinned handle vertices) with their triangles
hre = re.compile(args.handle_joints) if args.handle_joints else None
handle_k = {k for k, n in enumerate(jn) if hre and hre.search(n)}
sel_pos, sel_j, sel_w, sel_grp, tris = [], [], [], [], []
base = 0
for p, dom in zip(prims, dom_all):
    grp = np.full(len(dom), '', dtype=object)
    for k in set(dom.tolist()):
        if k == hand_k:
            grp[dom == k] = 'palm'
        elif k in fclass:
            grp[dom == k] = fclass[k] + ('_prox' if k in proximal_k else '')
        elif k in handle_k:
            grp[dom == k] = 'handle'
    keep = grp != ''
    if not keep.any():
        continue
    remap = np.full(len(dom), -1)
    remap[keep] = base + np.arange(keep.sum())
    t = remap[p['triangles']]
    tris.append(t[(t >= 0).all(1)])
    base += int(keep.sum())
    sel_pos.append(np.c_[p['positions'][keep], np.ones(keep.sum())])
    sel_j.append(p['joints'][keep])
    sel_w.append(p['weights'][keep])
    sel_grp.append(grp[keep])
pos = np.concatenate(sel_pos)
joi = np.concatenate(sel_j)
wei = np.concatenate(sel_w)
vgrp = np.concatenate(sel_grp).astype(str)
tris = np.concatenate(tris)
# samples: the vertices, then BARY points of every triangle; a sample's group is its nearest corner's (a triangle
# spanning two groups is split between them)
tg = vgrp[tris]
same = (tg[:, 0] == tg[:, 1]) & (tg[:, 1] == tg[:, 2])
tris_s = tris[same]
grp = np.concatenate([vgrp, np.repeat(tg[same, 0], len(BARY))])


def samples(X):
    pts = np.einsum('kj,tjc->tkc', BARY, X[tris_s]).reshape(-1, 3)
    return np.vstack([X, pts])


fing = {f: np.char.startswith(grp, f) for f in FINGERS}
palm = grp == 'palm'
dorsal = palm | np.char.endswith(grp, '_prox')
is_handle_s = grp == 'handle'
handle_tris = tris_s[tg[same, 0] == 'handle'] if handle_k else None

# attached prop: LOD0 triangles in the prop's scene space, sampled about one point per 0.4 cm square
PS = PN = None
if args.prop:
    pm = Model(Glb(args.prop))
    Wp = pm.world({})
    pts, isv = [], []
    rng = np.random.default_rng(7)
    for pr in pm.primitives:
        V = np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T
        V = V[:, :3]
        T = pr['triangles']
        A, B, Cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        area = np.linalg.norm(np.cross(B - A, Cc - A), axis=1) / 2
        ok = area > 1e-12
        A, B, Cc, area = A[ok], B[ok], Cc[ok], area[ok]
        cnt = np.minimum(np.ceil(area / 1.6e-5).astype(int), 400)
        idx = np.repeat(np.arange(len(A)), cnt)
        r1, r2 = rng.random(len(idx)), rng.random(len(idx))
        flip = r1 + r2 > 1
        r1[flip], r2[flip] = 1 - r1[flip], 1 - r2[flip]
        pts.append(A[idx] + (B[idx] - A[idx]) * r1[:, None] + (Cc[idx] - A[idx]) * r2[:, None])
        isv.append(np.zeros(len(idx), bool))
        pts.append(V)
        isv.append(np.ones(len(V), bool))
    PS = np.vstack(pts)
    PV = np.concatenate(isv)
    cP = PS.mean(0)
    u0 = np.linalg.eigh(np.cov((PS - cP).T))[1][:, -1]
    if args.axis_hint:
        u0 = unit(np.array([float(x) for x in args.axis_hint.split(',')]))
    PSh = np.c_[PS, np.ones(len(PS))]
    sock = ni[args.node]
    SOCK_REST_SCALE = float(np.cbrt(abs(np.linalg.det(m.world({})[sock][:3, :3]))))
    print(f'PROP {Path(args.prop).name}: {len(PS)} surface samples')
elif not handle_k:
    sys.exit('need --prop/--node or --handle-joints')

n_sign = 1.0 if args.side == 'R' else -1.0


def hand_frame(W):
    wrist = W[hand][:3, 3]
    kn = np.mean([W[roots[f]][:3, 3] for f in long_present], 0)
    h = unit(kn - wrist)
    a = W[roots['index']][:3, 3] - W[roots[ulnar]][:3, 3]
    span = float(np.linalg.norm(a))
    a = unit(a - h * (a @ h))
    n = n_sign * unit(np.cross(a, h))
    return wrist, kn, h, a, n, span


# palm surface (bind pose, open hand; a posed fist's curled fingers would read as palm)
Wb = np.zeros((len(names), 4, 4))
Wb[m.joints] = np.linalg.inv(m.inverse_binds)
_, kn_b, h_b, a_b, n_b, span_b = hand_frame(Wb)
w_hand = (wei * (joi == hand_k)).sum(1)
rel_b = pos[:, :3] - kn_b
plen_b = float(np.linalg.norm(kn_b - Wb[hand][:3, 3]))
box_b = (w_hand >= 0.6) & (np.abs(rel_b @ a_b) < span_b / 2 + 0.005) & (rel_b @ h_b > -0.3 * plen_b) & \
    (rel_b @ h_b < -0.005)
PALM_SURF = float(np.percentile(rel_b[box_b] @ n_b, 90)) if box_b.any() else 0.0
print(f'PALM surface {PALM_SURF * 100:.2f} cm palmar of the knuckle centroid ({int(box_b.sum())} bind vertices), '
      f'palm length {plen_b * 100:.1f} cm, span {span_b * 100:.1f} cm')


def posed(clip, t):
    W = m.world(m.sample(clip, t))
    pal = W[m.joints] @ m.inverse_binds
    X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', wei, pal[joi]), pos)[:, :3]
    return W, X


# bowstring clearance (lane F1, 2026-12-12; the gorgon's string ran through the heel of the bow hand): body vertices
# dominated by --string-joints (the string is body skin on its own joints), every string triangle edge sampled every
# ~3 mm, against the hand's skin samples and the wrist skin next to it (forearm-dominated vertices within 6 cm of the
# hand joint at bind: the cuff). Clearance = the nearest distance, cm.
STRING = None
if args.string_joints:
    sre = re.compile(args.string_joints)
    str_k = [k for k, n in enumerate(jn) if sre.search(n)]
    fore_k = jidx.get(m.parent[hand])
    hand_bind = np.linalg.inv(m.inverse_binds[hand_k])[:3, 3]
    s_pos, s_j, s_w, s_edges, w_pos, w_j, w_w = [], [], [], [], [], [], []
    s_base = 0
    for p, dom in zip(prims, dom_all):
        is_s = np.isin(dom, str_k)
        if is_s.any():
            remap = np.full(len(dom), -1)
            remap[is_s] = s_base + np.arange(is_s.sum())
            tt = remap[p['triangles']]
            tt = tt[(tt >= 0).all(1)]
            s_edges.append(np.unique(np.sort(np.r_[tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]], 1), axis=0))
            s_pos.append(np.c_[p['positions'][is_s], np.ones(is_s.sum())])
            s_j.append(p['joints'][is_s])
            s_w.append(p['weights'][is_s])
            s_base += int(is_s.sum())
        if fore_k is not None:
            is_w = (dom == fore_k) & (np.linalg.norm(p['positions'] - hand_bind, axis=1) < 0.06)
            if is_w.any():
                w_pos.append(np.c_[p['positions'][is_w], np.ones(is_w.sum())])
                w_j.append(p['joints'][is_w])
                w_w.append(p['weights'][is_w])
    if not s_pos:
        sys.exit(f'--string-joints {args.string_joints}: no body vertices on those joints')
    STRING = {'pos': np.concatenate(s_pos), 'j': np.concatenate(s_j), 'w': np.concatenate(s_w),
              'edges': np.concatenate(s_edges)}
    if w_pos:
        STRING.update(wpos=np.concatenate(w_pos), wj=np.concatenate(w_j), ww=np.concatenate(w_w))
    print(f"STRING {len(STRING['pos'])} vertices on {[jn[k] for k in str_k]}, {len(STRING['edges'])} edges; "
          f"wrist skin {len(STRING.get('wpos', []))} vertices")
STR_T = np.linspace(0.0, 1.0, 161)


def skin_pts(pal, P4, J, Wt):
    return np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', Wt, pal[J]), P4)[:, :3]


def frame(clip, t):
    out = frame_grip(clip, t)
    if STRING is None or out.get('prop_hidden'):
        return out
    W = m.world(m.sample(clip, t))
    pal = W[m.joints] @ m.inverse_binds
    S = skin_pts(pal, STRING['pos'], STRING['j'], STRING['w'])
    e = STRING['edges']
    pts = (S[e[:, 0]][:, None, :] * (1 - STR_T)[None, :, None] + S[e[:, 1]][:, None, :] * STR_T[None, :, None])
    tree_s = cKDTree(pts.reshape(-1, 3))
    _, X = posed(clip, t)
    H = samples(X)
    if 'wpos' in STRING:
        H = np.vstack([H, skin_pts(pal, STRING['wpos'], STRING['wj'], STRING['ww'])])
    d, _ = tree_s.query(H)
    out['string_clear_cm'] = round(float(d.min()) * 100, 2)
    if out['string_clear_cm'] < args.min_string_clear:
        out['fails'] = out['fails'] + ['string']
    return out


def frame_grip(clip, t):
    W, X = posed(clip, t)
    Xs = samples(X)
    wrist, kn, h, a, n, span = hand_frame(W)
    # handle surface this frame (samples, and which of them are mesh vertices)
    if PS is not None:
        S = W[sock]
        if np.cbrt(abs(np.linalg.det(S[:3, :3]))) < 0.05 * SOCK_REST_SCALE:  # zero-scale key: prop not shown
            return {'t': round(t, 4), 'prop_hidden': True, 'fails': []}
        Q_all = (PSh @ S.T)[:, :3]
        QV_all = PV
        uw = unit(S[:3, :3] @ u0)
        cw = S[:3, :3] @ cP + S[:3, 3]
    else:
        hv = X[np.unique(handle_tris)]
        Q_all = np.vstack([np.einsum('kj,tjc->tkc', BARY, X[handle_tris]).reshape(-1, 3), hv])
        QV_all = np.r_[np.zeros(len(Q_all) - len(hv), bool), np.ones(len(hv), bool)]
        cw = Q_all.mean(0)
        uw = np.linalg.svd(Q_all - cw)[2][0]
    C0 = kn - h * 0.012 + n * PALM_SURF
    s_all = (Q_all - cw) @ uw
    sC = (C0 - cw) @ uw
    slab = np.abs(s_all - sC) <= span / 2 + 0.02 if PS is not None else np.ones(len(Q_all), bool)
    if slab.sum() < 6:
        return {'t': round(t, 4), 'no_handle': True, 'fails': ['no_handle']}
    Q, QV = Q_all[slab], QV_all[slab]
    c = Q.mean(0)
    ev, evec = np.linalg.eigh(np.cov((Q - c).T))
    u = evec[:, -1] if ev[-1] > 3 * ev[-2] else uw
    if u @ uw < 0:
        u = -u
    v = Q - c
    rq = np.linalg.norm(v - np.outer(v @ u, u), axis=1)
    # radius: the median of the mesh vertices' radii (the polygon's circumradius, as L2) when the slab holds 8 or
    # more vertices; else (a long shaft with rings only at its ends) the 75th percentile of the surface samples
    R = float(np.median(rq[QV])) if QV.sum() >= 8 else float(np.percentile(rq, 75))
    C = C0 + n * (R + 0.002)
    d = C - c
    off_vec = d - u * (d @ u)
    off = float(np.linalg.norm(off_vec))
    ang = float(np.degrees(np.arccos(min(1.0, abs(u @ a)))))
    out = {'t': round(t, 4), 'offset_cm': round(off * 100, 2),
           'handle_palmar_of_channel_cm': round(float(-(off_vec @ n)) * 100, 2),
           'handle_tipward_of_channel_cm': round(float(-(off_vec @ h)) * 100, 2),
           'angle_deg': round(ang, 1), 'radius_cm': round(R * 100, 2), 'span_cm': round(span * 100, 2)}
    # back of the hand (L2): handle samples within the palm width around C, against the local dorsal skin
    sq = (Q - c) @ u
    sc = (C - c) @ u
    near = np.abs(sq - sc) <= span / 2 + 0.01
    D = Xs[dorsal]
    hd = -((D - kn) @ n)
    floor_back = float(np.percentile(hd[hd > np.percentile(hd, 50)], 10))
    Qn = Q[near]
    hq = -((Qn - kn) @ n)
    tree = cKDTree(np.c_[(D - kn) @ h, (D - kn) @ a])
    depth = -9.0
    for k, nb in enumerate(tree.query_ball_point(np.c_[(Qn - kn) @ h, (Qn - kn) @ a], 0.025)):
        depth = max(depth, float(hq[k] - (hd[nb].max() if nb else floor_back)))
    out['depth_cm'] = round(depth * 100, 2)
    # hand skin against the handle: distance to its sampled surface (gaps), and depth inside its cylinder (sink, L2)
    qt = cKDTree(Q)
    dist = qt.query(Xs)[0]
    sx = (Xs - c) @ u
    rx = np.linalg.norm((Xs - c) - np.outer(sx, u), axis=1)
    on = np.abs(sx - sc) <= span / 2 + 0.02
    e0 = unit(-n - u * (-n @ u))
    e1 = np.cross(u, e0)
    fails = []
    if off * 100 > args.max_offset or ang > args.max_angle:
        fails.append('channel')
    if depth * 100 > args.max_depth:
        fails.append('back')
    for f in FINGERS:
        if f not in roots:
            continue
        k = fing[f] & on
        gap = float(dist[k].min()) * 100 if k.any() else 99.0
        rec = {'gap_cm': round(gap, 2)}
        if f == 'thumb':
            other = fing['index'] | fing['middle']
            to_f = float(cKDTree(Xs[other]).query(Xs[fing['thumb']])[0].min()) * 100 if other.any() else 99.0
            rec['to_fingers_cm'] = round(to_f, 2)
            if min(gap, to_f) > args.max_thumb_gap:
                fails.append('thumb')
        else:
            # wrap: net angle the finger's joint chain (root .. tip extrapolated 0.8 x the last bone) turns round
            # the handle axis; a closed finger goes from the knuckle side round to the palm side
            jp = np.array([W[j][:3, 3] for j in chains[f]])
            wrap = 0
            if len(jp) >= 2:
                jp = np.vstack([jp, jp[-1] + (jp[-1] - jp[-2]) * 0.8])
                seg = np.array([jp[i] + (jp[i + 1] - jp[i]) * s_ for i in range(len(jp) - 1)
                                for s_ in np.linspace(0, 1, 7)])
                rvs = (seg - c) - np.outer((seg - c) @ u, u)
                th = np.arctan2(rvs @ e1, rvs @ e0)
                dth = (np.diff(th) + np.pi) % (2 * np.pi) - np.pi
                wrap = int(round(abs(float(np.degrees(dth.sum())))))
                # tip: where the extrapolated fingertip ends round the handle, 0 = distal of the axis (toward the
                # knuckles' side), 90 = in front (away from the palm), 180 = on the wrist side; a closed finger comes
                # back round past 180 toward the palm, a hook stops in front
                eh = unit(h - u * (h @ u))
                en = unit(n - u * (n @ u))
                rt = jp[-1] - c
                tip = float(np.degrees(np.arctan2(rt @ en, rt @ eh)))
                rec['tip_deg'] = int(round(tip if tip >= -90 else tip + 360))
            rec['wrap_deg'] = wrap
            gmax = args.max_gap_little if f == 'little' else args.max_gap
            if gap > gmax or (f != 'little' and wrap < args.min_cover):
                fails.append(f'wrap_{f}')
            if f != 'little' and rec.get('tip_deg', 999) < args.min_tip:
                fails.append(f'tip_{f}')
        out[f] = rec
    fing_on = (fing['index'] | fing['middle'] | fing['ring'] | fing['little'] | fing['thumb']) & \
        (np.abs(sx - sc) <= span / 2)
    sink = max(0.0, float((R - rx[fing_on]).max()) * 100) if fing_on.any() else 0.0
    out['sink_cm'] = round(sink, 2)
    if sink > args.max_sink:
        fails.append('sink')
    # front cover: seen from the palm side, how much of the handle's front (the half away from the palm, 40-140 deg
    # round the axis from the knuckle side) lies under finger skin that sits ON the handle (radius R - 0.3 .. R +
    # 2.5 cm), between the index and little finger roots along the axis. A closed fist covers most of it; a hook whose
    # fingertips sink into the handle, or stop at its edge, leaves the handle bare in front (the swordsman and brute
    # goblin, audit 2026-12-12).
    eh = unit(h - u * (h @ u))
    en = unit(n - u * (n @ u))
    froots = [W[roots[f]][:3, 3] for f in long_present]
    s_r = [float((p - c) @ u) for p in froots]
    s_lo, s_hi = min(s_r), max(s_r)
    nb_s = max(4, int(round((s_hi - s_lo) / 0.005)))
    rel = Xs - c
    th = np.degrees(np.arctan2(rel @ en, rel @ eh))
    longf = fing['index'] | fing['middle'] | fing['ring'] | fing['little']
    shell = longf & (rx > R - 0.003) & (rx < R + 0.025) & (sx >= s_lo) & (sx <= s_hi) & (th >= 40) & (th <= 140)
    occ = np.zeros((nb_s, 10), bool)
    if shell.any():
        bi = np.clip(((sx[shell] - s_lo) / (s_hi - s_lo + 1e-9) * nb_s).astype(int), 0, nb_s - 1)
        bj = np.clip(((th[shell] - 40) / 10).astype(int), 0, 9)
        occ[bi, bj] = True
    cover = float(occ.mean()) * 100
    out['front_cover_pct'] = round(cover, 1)
    if cover < args.min_front_cover:
        fails.append('front_cover')
    out['fails'] = fails
    return out


clips = args.clips.split(',') if args.clips else list(m.clips)
W0, X0 = posed(clips[0], 0.0)
_, kn0, _, _, n0, _ = hand_frame(W0)
dist0 = np.mean([(X0[np.char.startswith(vgrp, f) & ~np.char.endswith(vgrp, '_prox')] - kn0).mean(0) @ n0
                 for f in long_present])
print(f'SIGN distal finger skin {dist0 * 100:+.1f} cm along the palmar normal at {clips[0]} 0 s (handedness rule kept)')
report = {'body': args.body, 'side': args.side, 'prop': args.prop, 'node': args.node,
          'handle_joints': args.handle_joints, 'hand': names[hand],
          'roots': {f: names[j] for f, j in roots.items()}, 'ulnar': ulnar, 'fps': args.fps,
          'palm_surface_cm': round(PALM_SURF * 100, 2),
          'limits': {k: getattr(args, k) for k in ('max_offset', 'max_angle', 'max_depth', 'max_gap', 'max_gap_little',
                                                    'min_cover', 'min_tip', 'min_front_cover', 'max_thumb_gap',
                                                    'max_sink', 'string_joints', 'min_string_clear')},
          'clips': {}}


def score(r):
    if r.get('prop_hidden'):
        return -1.0
    if r.get('no_handle'):
        return 1e9
    s = max(0.0, r['offset_cm'] - args.max_offset) + max(0.0, r['depth_cm'] - args.max_depth) * 2 + \
        max(0.0, r['sink_cm'] - args.max_sink)
    for f in LONG:
        if f in r:
            s += max(0.0, r[f]['gap_cm'] - args.max_gap) + (max(0.0, args.min_cover - r[f]['wrap_deg']) / 60.0 if f != 'little' else 0.0)
            if f != 'little':
                s += max(0.0, args.min_tip - r[f].get('tip_deg', 999)) / 60.0
    if 'thumb' in r:
        s += max(0.0, min(r['thumb']['gap_cm'], r['thumb']['to_fingers_cm']) - args.max_thumb_gap)
    s += max(0.0, args.min_string_clear - r.get('string_clear_cm', 99.0))
    return s + len(r['fails']) * 0.01


all_ok = True
worst = None
for clip in clips:
    dur = m.clip_times(clip)[-1]
    nfr = max(2, int(round(dur * args.fps)) + 1)
    rows = [frame(clip, float(t)) for t in np.linspace(0.0, dur, nfr)]
    good = [r for r in rows if not r.get('no_handle') and not r.get('prop_hidden')]
    bad = [r for r in rows if r['fails']]
    wr = max(rows, key=score)
    summ = {'frames': nfr, 'failing_frames': len(bad), 'no_handle_frames': sum(bool(r.get('no_handle')) for r in rows),
            'prop_hidden_frames': sum(bool(r.get('prop_hidden')) for r in rows),
            'fail_kinds': sorted({f for r in bad for f in r['fails']}), 'worst_t': wr['t']}
    if good:
        for key in ('offset_cm', 'angle_deg', 'depth_cm', 'sink_cm'):
            summ[key + '_max'] = max(r[key] for r in good)
        summ['front_cover_min'] = min(r.get('front_cover_pct', 100.0) for r in good)
        if STRING is not None:
            summ['string_clear_min'] = min(r.get('string_clear_cm', 99.0) for r in good)
        summ['radius_cm'] = round(float(np.median([r['radius_cm'] for r in good])), 2)
        for f in FINGERS:
            if all(f in r for r in good):
                summ[f'{f}_gap_max'] = max(r[f]['gap_cm'] for r in good)
                if f != 'thumb':
                    summ[f'{f}_wrap_min'] = min(r[f]['wrap_deg'] for r in good)
                    summ[f'{f}_tip_min'] = min(r[f].get('tip_deg', 999) for r in good)
        if all('thumb' in r for r in good):
            summ['thumb_best_max'] = max(min(r['thumb']['gap_cm'], r['thumb']['to_fingers_cm']) for r in good)
    all_ok &= not bad
    report['clips'][clip] = {'summary': summ, 'worst': wr, 'frames': rows}
    if worst is None or score(wr) > score(worst[1]):
        worst = (clip, wr)
    cov = ' '.join(f"{f[0]}{summ.get(f + '_wrap_min', -1):3d}/{summ.get(f + '_tip_min', -1):3d}/"
                   f"{summ.get(f + '_gap_max', 99):5.2f}" for f in LONG if f in roots)
    print(f"{clip:14s} {'PASS' if not bad else 'FAIL'} {len(bad):3d}/{nfr:3d} {','.join(summ['fail_kinds']) or '-':34s} "
          f"off {summ.get('offset_cm_max', 99):5.2f} ang {summ.get('angle_deg_max', 99):4.1f} "
          f"depth {summ.get('depth_cm_max', 99):+5.2f} sink {summ.get('sink_cm_max', 99):4.2f} "
          f"R {summ.get('radius_cm', 0):4.2f} | front {summ.get('front_cover_min', -1):5.1f} | wrap/tip/gap {cov} "
          f"thumb {summ.get('thumb_best_max', 99):4.2f} "
          + (f"| string {summ.get('string_clear_min', 99):5.2f} " if STRING is not None else '')
          + f"| worst t {wr['t']}", flush=True)
report['pass'] = bool(all_ok)
report['worst'] = {'clip': worst[0], 'row': worst[1]}
if args.json:
    Path(args.json).write_text(json.dumps(report, indent=1))
print('GRIPAUDIT', 'PASS' if all_ok else 'FAIL', '| worst', worst[0], worst[1].get('t'), worst[1].get('fails'))
sys.exit(0 if all_ok else 1)
