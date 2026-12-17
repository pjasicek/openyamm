#!/usr/bin/env python3
"""Solve a closed fist (right or left hand, --side) around a held prop's handle and write it into every clip of a GLB.

rob_druid copy of rise_of_baa/scripts/fist_solve_rob.py (the grip lane's right-hand solver), 2026-12-11: --side L
mirrors the hand frame (the druid holds its spear in the left hand); the socket may hang under any node (the druid's
Spear hangs under B_Pelvis and is keyed rigidly to the left hand); and step 6 writes the fist only where the prop is
held: per key, the socket's offset in the hand frame against the reference pose's gives a weight (1 within
--held-tol, 0 beyond --held-tol + --held-ramp, smoothed over --smooth keys), and the key becomes the slerp from the
clip's own finger rotation to the solved one by that weight (the dropped spear in Death lets the hand open again).
--place here only prints the hand-local offset (PLACE_DL) and stops: apply it with shift_prop_in_hand.py, then solve. B_R_ below reads B_<side>_.

The grip lane's notes follow.

Works on the GLB's own rig (B_R_Hand, thumb B_R_Finger0/.001/.002, fingers B_R_Finger{1..4}{,1,2}) with the prop
rigid on a socket node under B_R_Hand (the prop GLB's mesh authored in that node's space, as actors.yml attaches it).
Reference pose: --clip at t=0 with the fingers at their rest rotations (the finger pose relative to the hand is one
constant pose in every clip of these models, so the hand frame of any clip serves). Everything is measured on the
posed SKIN (linear-blend skinning of the hand's vertices), not on bone lines. Steps:

1. Handle: axis = principal axis of the prop vertices within --near m of the socket origin; radius --radius; grip span
   --grip s0,s1 along that axis. Hand frame: fwd = wrist -> MCP centroid, across = little -> index MCP, palmar normal
   = across x fwd (a right hand).
2. --thumb-twist-fix: thumb vertices carrying forearm-twist weight (the MM7 titan's thumb, tip included, has ~19 %)
   give it to the hand (metacarpal segment) or to their own thumb joint (outer segments), on every mesh and LOD, so
   the thumb stays where the fist puts it whatever the wrist does.
3. --place: keep the handle's direction in the hand, move it (perpendicular to itself) so it crosses the palm
   --channel-back cm proximal of the MCP centroid and its surface clears the palm skin by --palm-clear cm, and
   (--centre) slide it along itself so the MCP centroid sits at --grip-at of the grip span. The socket node's rest
   translation and its translation keys in every clip take the same hand-local offset.
4. Fingers (index..little) from their rest pose: close the spread at the knuckle (turn about the palmar normal until
   the proximal phalanx is square to the handle), then flex the three joints about the handle axis; a coarse grid
   then coordinate refinement so each phalanx's skin touches the handle surface at --gap cm and no skin enters it;
   the tip joint bends at most 10 deg more than the middle one, and a weak --balance term shares the flex over
   the joints (MCP near PIP, DIP near 0.7 PIP) so no finger folds at one joint only. --pack: fingers 2-4 also
   turn at the knuckle (+-30 deg) so their proximal and middle phalanges lie against the finger before (no gap the
   handle shows through from the back, no fingertip hanging below the fist), never inside it. --wrap: each
   phalanx's mean skin radius about the handle axis is R + gap + its half thickness, so the whole bone curls round
   the handle (the nearest-vertex test alone lets a phalanx point away from the handle while its base touches).
5. Thumb: a free turn at its root (rotation vector) and the flex of its two outer joints (Powell, several starts) so
   its distal skin rests on the handle or on the index/middle finger skin (thumb over the index), within 60 deg of
   straight opposite the palm and within the index/middle slab, never inside the handle or those fingers, with the
   smallest root turn.
6. Write: every clip's rotation keys of the 15 right finger joints become the solved local rotation (constant, so no
   jitter), and the joints' rest rotations too (a clip without a channel holds the fist).

Usage: fist_solve_rob.py <body glb> <prop glb> <out glb> --socket Sword --radius 0.016 --grip -0.03,0.10
       [--place] [--centre] [--grip-at 0.5] [--channel-back 1.5] [--palm-clear 0.1] [--gap 0.1]
       [--thumb-twist-fix] [--clip Standing]
Writes <out glb> and <out glb>.fist.json (angles, placement, clearances)."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--socket', required=True)
ap.add_argument('--radius', type=float, required=True)
ap.add_argument('--grip', required=True)
ap.add_argument('--near', type=float, default=0.12)
ap.add_argument('--place', action='store_true')
ap.add_argument('--centre', action='store_true')
ap.add_argument('--grip-at', type=float, default=0.5)
ap.add_argument('--channel-back', type=float, default=1.5)
ap.add_argument('--palm-clear', type=float, default=0.1)
ap.add_argument('--gap', type=float, default=0.1)
ap.add_argument('--thumb-twist-fix', action='store_true')
ap.add_argument('--wrap', action='store_true', help='each phalanx bone curls round the handle (mean skin radius), '
                'not only its nearest vertex touching')
ap.add_argument('--wrap-target', type=float, default=0.0, help='deg: each finger covers at least this angle round '
                'the handle axis (the L7 gate\'s wrap), 0 = off')
ap.add_argument('--debug', action='store_true')
ap.add_argument('--pack', action='store_true', help='fingers 2-4 also turn at the knuckle to lie against the one before')
ap.add_argument('--pack-gap', type=float, default=0.4, help='cm: largest vertex distance that counts as touching')
ap.add_argument('--balance', type=float, default=2e-4, help='weight: flex shared MCP ~ PIP, DIP ~ 0.7 PIP')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--side', default='R', choices=('R', 'L'))
ap.add_argument('--flex-lo', default=None, help='deg: lower bound of every finger joint flex (a closed fist: 55)')
ap.add_argument('--flex-hi', default=None, help='deg: upper bound of every finger joint flex')
ap.add_argument('--straight-hand', action='store_true', help='every phalanx first laid on the hand forward line square '
                'to the handle, so the flex angles are absolute (MCP 80 = the proximal phalanx 80 deg from the palm plane)')
ap.add_argument('--open-after', action='store_true', help='the fist opens only after the prop has left (trailing smoothing of the held weight)')
ap.add_argument('--target-world', default=None, help='x,y,z: print the PLACE_DL that puts the shaft axis through it')
ap.add_argument('--fixed-flex', default=None, help='deg a1,a2,a3: every finger at this flex (no finger solve)')
ap.add_argument('--palm-allow', type=float, default=0.0, help='hole search: cm the shaft may sink into the palm skin')
ap.add_argument('--finger-allow', type=float, default=0.0, help='hole search: cm the shaft may sink into finger skin')
ap.add_argument('--enclose', type=float, default=2.0, help='hole search: cm from the shaft surface that counts as round it')
ap.add_argument('--max-open', type=float, default=100.0, help='hole search: largest open angle round the shaft (deg)')
ap.add_argument('--palm-weight', type=float, default=1.0, help='hole search: weight of the palm gap (deep in the palm)')
ap.add_argument('--hole-place', action='store_true', help='with --fixed-flex: find the shaft position in the hole of '
                'that fist (clear of every skin vertex, closest to the palm and the proximal phalanges), print its '
                'hand-local offset (PLACE_DL) and stop')
ap.add_argument('--held-tol', type=float, default=0.01, help='m: socket offset in the hand frame still counted held')
ap.add_argument('--held-ramp', type=float, default=0.05, help='m: from held to released')
ap.add_argument('--smooth', type=int, default=3, help='keys: half width of the weight smoothing window')
ap.add_argument('--straighten', action='store_true', help='each phalanx first turned onto the squared proximal direction (a straight finger square to the handle), so the flex about the handle axis curls it in one plane')
args = ap.parse_args()
SD = f'B_{args.side}_'

FING = (1, 2, 3, 4)
CH = {i: [f'{SD}Finger{i}', f'{SD}Finger{i}1', f'{SD}Finger{i}2'] for i in FING}
CH[0] = [f'{SD}Finger0', f'{SD}Finger0.001', f'{SD}Finger0.002']
ALL = [n for i in (0, 1, 2, 3, 4) for n in CH[i]]
GAP = args.gap / 100.0
PACK = args.pack_gap / 100.0

g = Glb(args.body)
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
if CH[0][1] not in ni:   # thumb joints named B_L_Finger01/02 (the druid's left hand)
    CH[0] = [f'{SD}Finger0', f'{SD}Finger01', f'{SD}Finger02']
    ALL = [n for i in (0, 1, 2, 3, 4) for n in CH[i]]
jn = [names[j] for j in m.joints]
R = args.radius
s0, s1 = (float(x) for x in args.grip.split(','))
report = {'body': args.body, 'prop': args.prop, 'socket': args.socket, 'radius_m': R, 'grip': [s0, s1],
          'gap_cm': args.gap}


def unit(v):
    return v / np.linalg.norm(v)


def rot(axis, ang):
    a = unit(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def rotvec(v):
    a = float(np.linalg.norm(v))
    return np.eye(3) if a < 1e-12 else rot(v / a, a)


# 2. thumb weights off the forearm twist (in memory for the solve, and in the document on every mesh for the write)
def twist_fix(joints, weights):
    j_tw, j_hand = jn.index(f'{SD}ForearmTwist'), jn.index(f'{SD}Hand')
    thumb = {jn.index(n) for n in CH[0]}
    dom = joints[np.arange(len(joints)), weights.argmax(1)]
    moved = 0
    for v in np.where(np.isin(dom, list(thumb)))[0]:
        k = np.where((joints[v] == j_tw) & (weights[v] > 0))[0]
        if not len(k):
            continue
        to = j_hand if dom[v] == jn.index(CH[0][0]) else dom[v]
        w = weights[v, k].sum()
        weights[v, k] = 0.0
        slot = np.where(joints[v] == to)[0]
        if len(slot):
            weights[v, slot[0]] += w
        else:
            joints[v, k[0]] = to
            weights[v, k[0]] = w
        moved += 1
    return moved


if args.thumb_twist_fix:
    moved_lod0 = sum(twist_fix(p['joints'], p['weights']) for p in m.primitives if p['skinned'])
    moved_all = 0
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            at = prim['attributes']
            if 'JOINTS_0' not in at:
                continue
            jacc, wacc = doc['accessors'][at['JOINTS_0']], doc['accessors'][at['WEIGHTS_0']]
            joints = g.accessor(at['JOINTS_0']).astype(np.int64)
            weights = g.accessor(at['WEIGHTS_0']).astype(np.float64)
            moved = twist_fix(joints, weights)
            if not moved:
                continue
            moved_all += moved
            view = doc['bufferViews'][wacc['bufferView']]
            start = view.get('byteOffset', 0) + wacc.get('byteOffset', 0)
            dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16}[wacc['componentType']]
            stride = view.get('byteStride', 0) or 4 * np.dtype(dt).itemsize
            vals = weights if dt is np.float32 else np.round(weights * np.iinfo(dt).max)
            if dt is not np.float32:  # keep the quantised sum exact
                vals[np.arange(len(vals)), vals.argmax(1)] += np.iinfo(dt).max - vals.sum(1)
            arr = np.ndarray((wacc['count'], 4), dtype=dt, buffer=g.bin, offset=start,
                             strides=(stride, np.dtype(dt).itemsize))
            arr[:] = vals.astype(dt)
            jview = doc['bufferViews'][jacc['bufferView']]
            jdt = {5121: np.uint8, 5123: np.uint16}[jacc['componentType']]
            jstart = jview.get('byteOffset', 0) + jacc.get('byteOffset', 0)
            jstride = jview.get('byteStride', 0) or 4 * np.dtype(jdt).itemsize
            jarr = np.ndarray((jacc['count'], 4), dtype=jdt, buffer=g.bin, offset=jstart,
                              strides=(jstride, np.dtype(jdt).itemsize))
            jarr[:] = joints.astype(jdt)
    report['thumb_twist_fix'] = {'lod0_vertices': moved_lod0, 'all_mesh_vertices': moved_all}
    print('THUMB TWIST FIX', report['thumb_twist_fix'], flush=True)

# reference pose with the fingers at their rest (bind-node) rotations
base = m.sample(args.clip, 0.0)
for n in ALL:
    j = ni[n]
    tr, q, sc = base.get(j, [x.copy() for x in m.rest[j]])
    base[j] = [tr, m.rest[j][1].copy(), sc]
W = m.world(base)

# hand-region skin (dominant joint) and the inputs to re-skin it
hand_idx = {k for k, n in enumerate(jn) if n == f'{SD}Hand' or n.startswith(f'{SD}Finger')}
rows = []
for p in m.primitives:
    if not p['skinned']:
        continue
    dom = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
    k = np.where(np.isin(dom, list(hand_idx)))[0]
    if len(k):
        rows.append((np.c_[p['positions'][k], np.ones(len(k))], p['joints'][k], p['weights'][k], dom[k]))
pos = np.concatenate([r[0] for r in rows])
joi = np.concatenate([r[1] for r in rows])
wei = np.concatenate([r[2] for r in rows])
domn = np.array([jn[d] for r in rows for d in r[3]])


def skin(Wm, mask=None):
    pal = Wm[m.joints] @ m.inverse_binds
    if mask is None:
        mask = slice(None)
    return np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', wei[mask], pal[joi[mask]]), pos[mask])[:, :3]


X0 = skin(W)
J = lambda n, Wm=W: Wm[ni[n]][:3, 3]  # noqa: E731
wrist = J(f'{SD}Hand')
mcp = np.array([J(CH[i][0]) for i in FING])
kn = mcp.mean(0)
fdir = unit(kn - wrist)
acr = mcp[0] - mcp[3]
acr = unit(acr - fdir * (acr @ fdir))
nrm = np.cross(acr, fdir)
if args.side == 'L':   # a mirrored hand: the palmar normal flips
    nrm = -nrm

# 1. handle in world
prop = Glb(args.prop)
pnode = prop.json['nodes'][0]
P = prop.accessor(prop.json['meshes'][pnode['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
near = P[np.linalg.norm(P, axis=1) < args.near]
c_loc = near.mean(0)
u_loc = np.linalg.eigh(np.cov((near - c_loc).T))[1][:, -1]
if u_loc[1] < 0:
    u_loc = -u_loc
S = W[ni[args.socket]]
C = S[:3, :3] @ c_loc + S[:3, 3]
A = unit(S[:3, :3] @ u_loc)


print('handle centre on the palmar side by', round(float((C - kn) @ nrm) * 100, 2), 'cm', flush=True)
report['handle_palmar_cm'] = round(float((C - kn) @ nrm) * 100, 2)
report['handle_axis_deg'] = {'to_fwd': round(float(np.degrees(np.arccos(abs(A @ fdir)))), 1),
                             'to_across': round(float(np.degrees(np.arccos(abs(A @ acr)))), 1),
                             'to_palmar': round(float(np.degrees(np.arccos(abs(A @ nrm)))), 1)}
print('handle axis angles', report['handle_axis_deg'], flush=True)


def radial(pts, c=None):
    v = pts - (C if c is None else c)
    al = v @ A
    return np.linalg.norm(v - np.outer(al, A), axis=1), al


# 3. placement of the handle in the palm channel
dl = np.zeros(3)
if args.place:
    target = kn - fdir * args.channel_back / 100.0
    d = target - C
    newC = C + (d - A * (d @ A))
    if args.centre:
        newC = newC + A * ((kn - newC) @ A - (s0 + args.grip_at * (s1 - s0)))
    palm = (domn == f'{SD}Hand') & (np.linalg.norm(X0 - kn, axis=1) < 0.07)
    side = unit(nrm - A * (nrm @ A))
    clear = 0.0
    for step in range(200):  # slide palmar (or back) until the palm skin clears the surface by palm_clear
        r, al = radial(X0[palm], newC)
        nr = np.abs(al - (kn - newC) @ A) < 0.05
        clear = r[nr].min() - R
        if abs(clear - args.palm_clear / 100.0) < 0.0005:
            break
        newC = newC + side * (args.palm_clear / 100.0 - clear) * 0.5
    delta = newC - C
    C = newC
    dl = np.linalg.inv(W[ni[f'{SD}Hand']][:3, :3]) @ delta  # hand-local offset (includes any hand scale)
    report['placement'] = {'delta_hand_frame_cm': {'fwd': round(float(delta @ fdir) * 100, 2),
                                                   'across': round(float(delta @ acr) * 100, 2),
                                                   'palmar': round(float(delta @ nrm) * 100, 2)},
                           'palm_clearance_cm': round(float(clear) * 100, 2)}
    print('PLACE', report['placement'], flush=True)
    print('PLACE_DL', *[round(float(x), 5) for x in dl], flush=True)   # this copy: --place only measures
    raise SystemExit(0)
report['mcp_centre_on_grip'] = round(float((((kn - C) @ A) - s0) / (s1 - s0)), 3)
print('MCP centroid at', report['mcp_centre_on_grip'], 'of the grip span', flush=True)


# posing a chain: each joint's world rotation is pre-multiplied by a turn; positions follow by FK about the pivots
def pose_chain(Wm, chain, turns):
    """turns[k]: the world turn applied to joint k (cumulative: includes the turns of its parents in the chain)."""
    Wn = Wm.copy()
    prev_old, prev_new, prev_turn = None, None, None
    for n, T in zip(chain, turns):
        j = ni[n]
        M = Wm[j].copy()
        p_old = M[:3, 3].copy()
        p_new = p_old if prev_old is None else prev_new + prev_turn @ (p_old - prev_old)
        M[:3, :3] = T @ M[:3, :3]
        M[:3, 3] = p_new
        Wn[j] = M
        prev_old, prev_new, prev_turn = p_old, p_new, T
    return Wn


def seg_masks(i):
    return [domn == n for n in CH[i]]


# 4. fingers
E1 = np.cross(A, nrm)
E1 /= np.linalg.norm(E1)
E2 = np.cross(A, E1)
Wcur = W.copy()
angles = {}
prev_tree = None
for i in FING:
    js = [J(n, Wcur) for n in CH[i]]
    d = js[1] - js[0]
    sp = min(np.radians(np.arange(-45, 46, 1)), key=lambda a: (round(abs(unit(rot(nrm, a) @ d) @ A), 2), abs(a)))
    ax = A.copy()
    d2 = rot(nrm, sp) @ d
    if (rot(ax, 0.3) @ d2) @ nrm < d2 @ nrm:
        ax = -ax
    fmask = np.isin(domn, CH[i])
    segs = [k[fmask] for k in seg_masks(i)]
    pack = args.pack and prev_tree is not None
    # half thickness of each phalanx (skin to its bone line at the reference pose), for --wrap
    Xr = skin(Wcur, fmask)
    js3 = js + [js[2] + (js[2] - js[1]) / np.linalg.norm(js[2] - js[1]) * 0.03]
    thick = []
    for k_, sk in enumerate(segs):
        a_, b_ = js3[k_], js3[k_ + 1]
        ab = b_ - a_
        tt = np.clip(((Xr[sk] - a_) @ ab) / (ab @ ab), 0, 1)
        thick.append(float(np.median(np.linalg.norm(Xr[sk] - (a_ + np.outer(tt, ab)), axis=1))) if sk.any() else 0.008)

    tipc = skin(Wcur, np.isin(domn, CH[i][2]))
    seg_dirs = [unit(js[1] - js[0]), unit(js[2] - js[1]), unit(tipc.mean(0) - js[2]) if len(tipc) else unit(js[2] - js[1])]

    def align(u_, v_):
        c_ = float(np.clip(u_ @ v_, -1, 1))
        ax_ = np.cross(u_, v_)
        if np.linalg.norm(ax_) < 1e-9:
            return np.eye(3)
        return rot(ax_, np.arccos(c_))

    fperp = unit(fdir - A * (fdir @ A))
    if args.straight_hand:   # flex measured from the hand's own straight line: the base keys' curl does not add up
        ax = A.copy()
        if (rot(ax, 0.3) @ fperp) @ nrm < fperp @ nrm:
            ax = -ax

    def turns_of(a):
        Rs = rot(nrm, sp + a[0])
        if args.straight_hand:
            t_ = rot(nrm, a[0]) @ fperp
            St = [align(dd_, t_) for dd_ in seg_dirs]
        elif args.straighten:   # each phalanx onto the turned proximal direction: a straight finger square to the handle
            t_ = Rs @ seg_dirs[0]
            St = [align(dd_, t_) for dd_ in seg_dirs]
        else:
            St = [Rs, Rs, Rs]
        return [rot(ax, a[1]) @ St[0], rot(ax, a[1] + a[2]) @ St[1], rot(ax, a[1] + a[2] + a[3]) @ St[2]]

    def fcost(a):
        a1, a2, a3 = a[1:]
        X = skin(pose_chain(Wcur, CH[i], turns_of(a)), fmask)
        r, al = radial(X)
        on = (al >= s0 - 0.005) & (al <= s1 + 0.005)
        c = 400.0 * float(np.sum(np.clip(R - r[on], 0, None) ** 2))  # no skin inside the handle
        for sk, th_ in zip(segs, thick):
            k = sk & on
            if k.any():
                c += (float(r[k].min()) - R - GAP) ** 2  # every phalanx touches
            if args.wrap and sk.any():  # its whole bone curls round the handle: mean skin radius R + gap + thickness
                c += (float(r[sk].mean()) - R - GAP - th_) ** 2
        if args.wrap_target > 0:  # the angle the finger covers round the handle axis (the L7 gate's wrap)
            near_ = (r < 0.035) & on
            if near_.sum() > 2:
                v_ = X[near_] - C
                ang = np.sort(np.degrees(np.arctan2(v_ @ E2, v_ @ E1)) % 360)
                wrap = 360 - float(np.diff(np.r_[ang, ang[0] + 360]).max())
            else:
                wrap = 0.0
            c += 1e-6 * max(0.0, args.wrap_target - wrap) ** 2
        c += 0.01 * max(0.0, a3 - a2 - np.radians(10)) ** 2
        c += args.balance * ((a2 - a1) ** 2 + (a3 - 0.7 * a2) ** 2)  # flex shared over the joints, as a fist does
        if pack:  # lie against the finger solved before it: proximal and middle phalanges touch it, never enter it
            dn = prev_tree.query(X)[0]
            for sk in segs[:2]:
                c += max(0.0, float(dn[sk].min()) - PACK) ** 2
            c += 100.0 * float(np.sum(np.clip(0.4 * PACK - dn, 0, None) ** 2))
            c += 1e-4 * a[0] ** 2
        return c

    lo = np.radians([-30 if pack else 0, -20, 0, 0])
    hi = np.radians([30 if pack else 0, 110, 110, 90])
    if args.flex_lo is not None:     # a closed fist: every joint flexed at least this much (one value or a1,a2,a3)
        lo[1:] = np.radians([float(x) for x in args.flex_lo.split(',')] * (3 if ',' not in args.flex_lo else 1))
    if args.flex_hi is not None:
        hi[1:] = np.radians([float(x) for x in args.flex_hi.split(',')] * (3 if ',' not in args.flex_hi else 1))
    grid = [np.radians(np.arange(np.degrees(lo[k]), np.degrees(hi[k]) + 0.1, 10)) for k in (1, 2, 3)]
    best = (1e9, None)
    if args.fixed_flex is None:
        FF = None
    else:
        ff_ = args.fixed_flex.split('/')
        ff_ = ff_[FING.index(i)] if len(ff_) > 1 else ff_[0]
        FF = np.radians([0.0] + [float(x) for x in ff_.split(',')])
    if FF is not None:
        best = (fcost(FF), FF)
    for ds in (np.radians(np.arange(-30, 31, 6) if pack else [0]) if FF is None else []):
        for a1 in grid[0]:
            for a2 in grid[1]:
                for a3 in grid[2]:
                    c = fcost((ds, a1, a2, a3))
                    if c < best[0]:
                        best = (c, np.array([ds, a1, a2, a3]))
    step = np.radians(5.0)
    while step > np.radians(0.4) and FF is None:
        improved = True
        while improved:
            improved = False
            for k in ([0, 1, 2, 3] if pack else [1, 2, 3]):
                for sgn in (-1, 1):
                    trial = best[1].copy()
                    trial[k] = np.clip(trial[k] + sgn * step, lo[k], hi[k])
                    c = fcost(trial)
                    if c < best[0] - 1e-14:
                        best, improved = (c, trial), True
        step /= 2
    if args.debug:
        for dk, dv in ((1, 15), (2, 15), (3, 15), (2, 30), (3, 30), (1, -15)):
            tr_ = best[1].copy()
            tr_[dk] += np.radians(dv)
            X = skin(pose_chain(Wcur, CH[i], turns_of(tr_)), fmask)
            r, al = radial(X)
            on = (al >= s0 - 0.005) & (al <= s1 + 0.005)
            pen = np.clip(R - r[on], 0, None)
            segpen = [round(float(np.clip(R - r[sk & on], 0, None).max(initial=0)) * 100, 2) for sk in segs]
            print(f'  debug finger {i} joint {dk} {dv:+d} deg: cost {fcost(tr_):.5f} (best {best[0]:.5f}) '
                  f'max depth per phalanx cm {segpen}', flush=True)
    Wcur = pose_chain(Wcur, CH[i], turns_of(best[1]))
    prev_tree = cKDTree(skin(Wcur, fmask))
    angles[i] = {'spread_deg': round(float(np.degrees(sp + best[1][0])), 1),
                 'flex_deg': [round(float(np.degrees(x)), 1) for x in best[1][1:]], 'cost': float(best[0])}
    if pack:
        dn = prev_tree.query(skin(Wcur, np.isin(domn, CH[i - 1])))[0]
        angles[i]['to_previous_finger_cm'] = round(float(dn.min()) * 100, 2)
    print('finger', i, angles[i], flush=True)

if args.target_world:   # the shaft's axis through a world point (Standing 0, e.g. from fist2d.py)
    tw = np.array([float(v_) for v_ in args.target_world.split(',')])
    delta = tw - C
    delta -= A * (delta @ A)
    dl = np.linalg.inv(W[ni[f'{SD}Hand']][:3, :3]) @ delta
    print('TARGET move cm fwd/across/palmar', round(float(delta @ fdir) * 100, 2), round(float(delta @ acr) * 100, 2),
          round(float(delta @ nrm) * 100, 2), flush=True)
    print('PLACE_DL', *[round(float(x), 5) for x in dl], flush=True)
    raise SystemExit(0)
if args.hole_place:   # the shaft into the fist's hole
    Xall = skin(Wcur)
    fd = unit(fdir - A * (fdir @ A))
    nm = unit(np.cross(A, fd))
    if nm @ nrm < 0:
        nm = -nm
    groups = {'palm': domn == f'{SD}Hand', 'proximal': np.isin(domn, [CH[k][0] for k in FING]),
              'middle': np.isin(domn, [CH[k][1] for k in FING]), 'distal': np.isin(domn, [CH[k][2] for k in FING])}
    bestp = None
    diag = {'clear': 0, 'best_open': 360.0}
    for x in np.arange(-0.08, 0.0801, 0.002):
        for y in np.arange(-0.08, 0.0801, 0.002):
            Cn = C + fd * x + nm * y
            r, al = radial(Xall, Cn)
            on = (al >= s0 - 0.01) & (al <= s1 + 0.01)
            if not on.any():
                continue
            pal_ = groups['palm'] & on
            fin_ = on & ~groups['palm']
            if (fin_.any() and r[fin_].min() < R - args.finger_allow / 100) or                     (pal_.any() and r[pal_].min() < R - args.palm_allow / 100):
                continue
            v_ = Xall[on & (r < R + args.enclose / 100)] - Cn          # enclosed: skin all round within 2 cm of the surface
            if len(v_) < 8:
                continue
            v_ -= np.outer(v_ @ A, A)
            ang_ = np.sort(np.degrees(np.arctan2(v_ @ nm, v_ @ fd)) % 360)
            diag['clear'] += 1
            diag['best_open'] = min(diag['best_open'], float(np.diff(np.r_[ang_, ang_[0] + 360]).max()))
            if np.diff(np.r_[ang_, ang_[0] + 360]).max() > args.max_open:
                continue
            gaps = {k: float(r[on & v].min() - R) if (on & v).any() else 1.0 for k, v in groups.items()}
            score = args.palm_weight * gaps['palm'] + gaps['proximal'] + 0.5 * gaps['middle']
            if bestp is None or score < bestp[0]:
                bestp = (score, Cn, gaps)
    if bestp is None:
        raise SystemExit(f'no shaft position clears that fist: {diag}')
    delta = bestp[1] - C
    dl = np.linalg.inv(W[ni[f'{SD}Hand']][:3, :3]) @ delta
    print('HOLE gaps cm', {k: round(v * 100, 2) for k, v in bestp[2].items()},
          'move cm fwd/palmar', round(float(delta @ fd) * 100, 2), round(float(delta @ nm) * 100, 2),
          'shaft from the MCP centroid cm fwd/palmar', round(float((bestp[1] - kn) @ fd) * 100, 2),
          round(float((bestp[1] - kn) @ nm) * 100, 2), flush=True)
    print('PLACE_DL', *[round(float(x), 5) for x in dl], flush=True)
    raise SystemExit(0)

# 5. thumb
tmask = np.isin(domn, CH[0])
distal = (domn == CH[0][2])[tmask]
Xf = skin(Wcur, np.isin(domn, CH[1] + CH[2]))
tree_f = cKDTree(Xf)
far_dir = unit(nrm - A * (nrm @ A))
s_band = sorted([float(np.mean(radial(skin(Wcur, np.isin(domn, CH[k])))[1])) for k in (1, 2)])
jt = [J(n, Wcur) for n in CH[0]]
f_rest = unit(np.cross(unit(jt[1] - jt[0]), nrm))
tip0 = skin(Wcur, np.isin(domn, CH[0][2])).mean(0)
if (rot(f_rest, 0.3) @ (tip0 - jt[1])) @ nrm < (tip0 - jt[1]) @ nrm:
    f_rest = -f_rest
SPACING = 0.002  # vertex-to-vertex distance of two touching skins


def thumb_world(prm):
    Rr = rotvec(prm[:3])
    f = Rr @ f_rest
    return pose_chain(Wcur, CH[0], [Rr, rot(f, prm[3]) @ Rr, rot(f, prm[3] + prm[4]) @ Rr])


def thumb_cost(prm):
    X = skin(thumb_world(prm), tmask)
    r, al = radial(X)
    df = tree_f.query(X)[0]
    xd, rd, ald, dfd = X[distal], r[distal], al[distal], df[distal]
    contact = min(float(rd.min()) - R, float(dfd.min()) - SPACING)
    c = 4.0 * (contact - GAP) ** 2
    c += 400.0 * float(np.sum(np.clip(R - r, 0, None) ** 2))
    c += 100.0 * float(np.sum(np.clip(0.8 * SPACING - df, 0, None) ** 2))
    cen = xd.mean(0)
    rc, sc = radial(cen[None])
    v = cen - C - A * sc[0]
    c += 0.01 * max(0.0, 0.5 - float(unit(v) @ far_dir)) ** 2
    c += 4.0 * (max(0.0, s_band[0] - 0.01 - sc[0]) ** 2 + max(0.0, sc[0] - s_band[1] - 0.01) ** 2)
    c += 1e-5 * float(prm[:3] @ prm[:3])
    c += 10 * float(np.sum(np.clip(np.radians(-10) - prm[3:], 0, None) ** 2 + np.clip(prm[3:] - np.radians(90), 0,
                                                                                           None) ** 2))
    return c


best = None
rng = np.random.default_rng(7)
for x0 in [np.zeros(5)] + [np.r_[rng.normal(0, 0.7, 3), rng.uniform(0, 1.2, 2)] for _ in range(11)]:
    res = minimize(thumb_cost, x0, method='Powell', options={'xtol': 1e-4, 'ftol': 1e-12, 'maxfev': 3000})
    if best is None or res.fun < best.fun:
        best = res
Wcur = thumb_world(best.x)
angles[0] = {'root_turn_deg': round(float(np.degrees(np.linalg.norm(best.x[:3]))), 1),
             'flex_deg': [round(float(np.degrees(x)), 1) for x in best.x[3:]], 'cost': float(best.fun)}
print('thumb', angles[0], flush=True)
report['angles'] = angles

# local rotations from the solved world matrices
Rn = lambda Wm, n: Wm[ni[n]][:3, :3] / np.linalg.norm(Wm[ni[n]][:3, :3], axis=0, keepdims=True)  # noqa: E731
local = {}
for i in (0, 1, 2, 3, 4):
    parent = f'{SD}Hand'
    for n in CH[i]:
        local[n] = matrix_quaternion(Rn(Wcur, parent).T @ Rn(Wcur, n))
        parent = n

# check: rebuild the finger subtree from the local rotations and measure the skin
Wn = W.copy()
for n in ALL:
    j = ni[n]
    M = np.eye(4)
    M[:3, :3] = quaternion_matrix(local[n]) * np.asarray(base[j][2])[None, :]
    M[:3, 3] = base[j][0]
    Wn[j] = Wn[m.parent[j]] @ M
X1 = skin(Wn)
report['rebuild_joint_dev_mm'] = {n: round(float(np.linalg.norm(Wn[ni[n]][:3, 3] - Wcur[ni[n]][:3, 3])) * 1000, 2)
                                  for n in ALL}
print('rebuild joint deviation mm', report['rebuild_joint_dev_mm'], flush=True)
check = {}
for i in (0, 1, 2, 3, 4):
    k = np.isin(domn, CH[i])
    r, al = radial(X1[k])
    on = (al >= s0 - 0.01) & (al <= s1 + 0.01)
    check[i] = round(float((r[on] - R).min()) * 100, 2) if on.any() else None
r, al = radial(X1[domn == f'{SD}Hand'])
on = (al >= s0) & (al <= s1)
check['palm'] = round(float((r[on] - R).min()) * 100, 2) if on.any() else None
check['thumb_to_index_middle_skin'] = round(float(cKDTree(X1[np.isin(domn, CH[1] + CH[2])]).query(
    X1[np.isin(domn, CH[0])])[0].min()) * 100, 2)
check['rebuild_vs_solve_max_mm'] = round(float(np.abs(X1 - skin(Wcur)).max()) * 1000, 3)
report['skin_clearance_cm'] = check
print('skin clearance cm (negative = inside the handle)', check, flush=True)
report['local_rotations'] = {n: [round(float(x), 6) for x in q] for n, q in local.items()}

# 6. write: finger keys and rests, socket offset
for n, q in local.items():
    doc['nodes'][ni[n]]['rotation'] = [float(x) for x in q]
sock = ni[args.socket]
t_old = np.array(doc['nodes'][sock].get('translation', [0.0, 0.0, 0.0]))
if args.place:
    doc['nodes'][sock]['translation'] = (t_old + dl).tolist()


def overwrite(acc_index, values):
    acc = doc['accessors'][acc_index]
    view = doc['bufferViews'][acc['bufferView']]
    if acc['componentType'] != 5126 or view.get('byteStride', 0) not in (0, 4 * values.shape[1]):
        raise SystemExit(f'accessor {acc_index} is not tightly packed float32')
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    data = np.ascontiguousarray(values, np.float32).tobytes()
    g.bin[start:start + len(data)] = data
    acc['min'] = values.min(0).astype(float).tolist()
    acc['max'] = values.max(0).astype(float).tolist()


uses = {}
for an in doc.get('animations', []):  # channels reading each output accessor
    for ch in an['channels']:
        o = an['samplers'][ch['sampler']]['output']
        uses[o] = uses.get(o, 0) + 1
hand_n, sock = ni[f'{SD}Hand'], ni[args.socket]
L_ref = np.linalg.inv(W[hand_n]) @ W[sock]


def held_weights(clip, times):
    dev = []
    for t in times:
        Wt = m.world(m.sample(clip, float(t)))
        L = np.linalg.inv(Wt[hand_n]) @ Wt[sock]
        dev.append(float(np.linalg.norm(L[:3, 3] - L_ref[:3, 3])))
    w = np.clip(1 - (np.array(dev) - args.held_tol) / args.held_ramp, 0, 1)
    if args.smooth > 0 and len(w) > 1 and args.open_after:
        # trailing window: the fist stays shut on every key before the prop leaves and opens over the next keys
        k = 2 * args.smooth
        pad = np.r_[np.repeat(w[0], k), w]
        w = np.convolve(pad, np.ones(k + 1) / (k + 1), mode='valid')
    elif args.smooth > 0 and len(w) > 1:
        k = args.smooth
        pad = np.r_[np.repeat(w[0], k), w, np.repeat(w[-1], k)]
        w = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), mode='valid')
    return w


def slerp(q0, q1, t):
    if q0 @ q1 < 0:
        q1 = -q1
    d = float(np.clip(q0 @ q1, -1, 1))
    if d > 0.9995:
        q = q0 + t * (q1 - q0)
    else:
        th = np.arccos(d)
        q = (np.sin((1 - t) * th) * q0 + np.sin(t * th) * q1) / np.sin(th)
    return q / np.linalg.norm(q)


changed = 0
weights_report = {}
clip_of = {ai: name for name, ai in m.clips.items()}
for ai, an in enumerate(doc.get('animations', [])):
    for ch in an['channels']:
        node = ch['target']['node']
        path = ch['target']['path']
        smp = an['samplers'][ch['sampler']]
        if names[node] not in local or path != 'rotation':
            continue
        times = g.accessor(smp['input']).reshape(-1)
        old = g.accessor(smp['output']).astype(float).reshape(-1, 4)
        q1 = np.asarray(local[names[node]], float)
        st = next((an['samplers'][c['sampler']]['input'] for c in an['channels']
                   if c['target']['node'] == sock and c['target']['path'] == 'translation'), None)
        dense = g.accessor(st).reshape(-1) if st is not None else times
        wd = held_weights(clip_of[ai], dense)
        if wd.max() - wd.min() > 1e-3 and len(dense) > len(times):   # the fist opens or closes inside the clip:
            def sample_old(t):                                         # finger keys on the socket's time base
                k = int(np.searchsorted(times, t, side='right')) - 1
                if k < 0:
                    return old[0] / np.linalg.norm(old[0])
                if k >= len(times) - 1:
                    return old[-1] / np.linalg.norm(old[-1])
                f = (t - times[k]) / max(times[k + 1] - times[k], 1e-9)
                return slerp(old[k] / np.linalg.norm(old[k]), old[k + 1] / np.linalg.norm(old[k + 1]), float(f))
            vals = np.array([slerp(sample_old(float(t)), q1, float(w_)) for t, w_ in zip(dense, wd)])
            an['samplers'].append({'input': st, 'output': g.append_accessor(vals, 'VEC4'),
                                   'interpolation': 'LINEAR'})
            ch['sampler'] = len(an['samplers']) - 1
            weights_report[clip_of[ai]] = [round(float(wd.min()), 3), round(float(wd.max()), 3), 'dense']
            changed += 1
            continue
        w = held_weights(clip_of[ai], times)
        vals = np.array([slerp(old[k] / np.linalg.norm(old[k]), q1, float(w[k])) for k in range(len(times))])
        weights_report[clip_of[ai]] = [round(float(w.min()), 3), round(float(w.max()), 3)]
        if uses[smp['output']] == 1:
            overwrite(smp['output'], vals)
        else:
            an['samplers'].append({'input': smp['input'], 'output': g.append_accessor(vals, 'VEC4'),
                                   'interpolation': smp.get('interpolation', 'LINEAR')})
            ch['sampler'] = len(an['samplers']) - 1
        changed += 1
report['held_weight_min_max'] = weights_report
print('held weight per clip (min, max)', weights_report, flush=True)
socket_keys = []
report['channels_written'] = changed
if socket_keys:
    report['socket_keys_max_dev_from_rest_m'] = max(socket_keys)
g.write(args.out)
Path(args.out + '.fist.json').write_text(json.dumps(report, indent=1))
print('WROTE', args.out, changed, 'channels', flush=True)
