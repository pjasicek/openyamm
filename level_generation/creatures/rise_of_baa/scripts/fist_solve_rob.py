#!/usr/bin/env python3
"""Solve a closed right fist around a held prop's handle and write it into every clip of a GLB (no Blender).

Works on the GLB's own rig, either hand (--side; chains found by joint name: B_R_Finger0..4, Bip01 L Index1..,
Index1_L..; a hand without a ring finger too) with the prop rigid on a socket node under the hand (the prop GLB's mesh authored in that node's space, as actors.yml attaches it).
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

Options added for the grip fixes (2026-12-11, see --help): --side L, --keep-motion (the clip's own finger motion on
top of the fist), --fingers (solve only some chains, e.g. 0 = the thumb alone), --near-hand (find the handle at the
palm channel, whole rings refitted: a club whose socket origin is not on its grip), --thumb-min-flex (15 curls the
thumb over the index), --virtual (a support hand's fist round a virtual shaft, for support_hand_rob.py).

Usage: fist_solve_rob.py <body glb> <prop glb> <out glb> --socket Sword --radius 0.016 --grip -0.03,0.10
       [--side R|L] [--place] [--centre] [--grip-at 0.5] [--channel-back 1.5] [--palm-clear 0.1] [--gap 0.1]
       [--wrap] [--pack] [--keep-motion] [--fingers 0,1,2,3,4] [--near-hand 0.06] [--thumb-min-flex -10]
       [--virtual [--virtual-tilt 0]] [--thumb-twist-fix] [--clip Standing]
Writes <out glb> and <out glb>.fist.json (angles, placement, clearances, handle_hand_local)."""
import argparse
import json
import re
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
ap.add_argument('--keep-motion', action='store_true', help='each finger key = the fist times the clip\'s own turn away '
                'from its holding pose (reference clip t=0): a hand that opens to drop the prop in Death still opens')
ap.add_argument('--side', default='R', choices=['R', 'L'], help='the holding hand (the rig is found by joint names: '
                'B_R_Finger.., Bip01 L Index1.., Index1_L.., as grip_audit_gate.py finds it)')
ap.add_argument('--fingers', default='0,1,2,3,4', help='chains to solve (0 thumb .. 4 little); the others keep the '
                'clips\' own keys and are solved against as they are held (reference clip, t = 0)')
ap.add_argument('--near-hand', type=float, default=0.0, help='m: find the handle at the hand instead of at the socket '
                'origin: the prop vertices within this distance of the palm channel point (a club whose socket '
                'origin is not on its grip); C = their centroid, the axis points to the index side')
ap.add_argument('--thumb-min-flex', type=float, default=-10.0, help='deg: lowest flex of the thumb\'s two outer joints '
                '(15-20 curls it over the index as a fist does; -10 lets it lie straight across)')
ap.add_argument('--virtual', action='store_true', help='a support hand: the handle is a cylinder of --radius across '
                'the palm (the knuckle line turned --virtual-tilt deg about the palm normal), placed on the palm skin '
                'by --place; the prop is not read for it and the socket is not moved. The fist goes into the .fist.json '
                '(local_rotations, handle_hand_local) for support_hand_rob.py; the written GLB holds it in every clip')
ap.add_argument('--virtual-tilt', type=float, default=0.0)
ap.add_argument('--open', type=float, default=0.0, help='deg: the fingers\' three joints may also open (extend) this '
                'far from their rest rotations (a hand grafted as a closed fist, the witch: its fingertips lie in the '
                'palm hollow, so with flex >= 0 a thin handle placed on the palm pads stays outside the curl); '
                '0 = flex only, as before')
ap.add_argument('--enclose', action='store_true', help='each finger\'s middle phalanx must lie on the far (palmar) '
                'side of the handle, so the handle is inside the fist ring (the witch v8: with the touch and wrap '
                'terms alone the fingers curled between the palm and a thin wand, which lay across the fist\'s front)')
ap.add_argument('--cover', type=float, default=0.0, help='weight per radian: each finger reaches as far round the handle '
                'from its knuckle as it can (a closed fist, not a hook: lane F1 2026-12-12), its skin at most '
                '--cover-depth cm inside the handle')
ap.add_argument('--cover-depth', type=float, default=0.15)
ap.add_argument('--thumb-front', type=float, default=0.01, help='weight: the thumb tip lies across the front of the '
                'handle (lane F1: 10 puts it over the fingers instead of flat along the palm)')
ap.add_argument('--thumb-front-cos', type=float, default=0.5, help='cosine of the largest angle between the thumb tip '
                'and straight in front of the handle')
ap.add_argument('--enclose-weight', type=float, default=10.0, help='weight of --enclose (lane F1 2026-12-12: higher '
                'makes short gauntlet fingers fold over the front of the handle instead of resting as a hook)')
ap.add_argument('--palm-shift', type=float, default=0.0, help='cm: after --place\'s palm clearance, move the handle '
                'this far along the palmar normal (negative = towards the back of the hand), into a pocket measured '
                'beforehand (the witch: the pads of a grafted fist stop the clearance 2.2 cm short of its hollow)')
args = ap.parse_args()
SOLVE = {int(x) for x in args.fingers.split(',')}
GAP = args.gap / 100.0
PACK = args.pack_gap / 100.0

g = Glb(args.body)
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]


# the hand's chains by joint name, any rig (grip_audit_gate.py's rule): 0 thumb, 1 index, 2 middle, 3 ring, 4 little
def side_of(name):
    if re.search(r'(^|[\s_.])R([\s_.]|$)', name) or re.match(r'right', name, re.I):
        return 'R'
    if re.search(r'(^|[\s_.])L([\s_.]|$)', name) or re.match(r'left', name, re.I):
        return 'L'
    return None


def finger_of(name):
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


_dom = np.concatenate([p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
                       for p in m.primitives if p['skinned']])
_cnt = np.bincount(_dom, minlength=len(m.joints))
_jk = {j: k for k, j in enumerate(m.joints)}
_fj = {j: finger_of(names[j]) for j in m.joints if side_of(names[j]) == args.side and finger_of(names[j]) is not None}
CH = {}
for j, f in _fj.items():
    if _fj.get(m.parent[j]) == f:
        continue
    ch = [j]
    while len(ch) < 3:
        kids = [x for x in doc['nodes'][ch[-1]].get('children', []) if _fj.get(x) == f]
        if not kids:
            break
        ch.append(max(kids, key=lambda x: _cnt[_jk[x]]))
    if f not in CH or _cnt[_jk[j]] > _cnt[_jk[ni[CH[f][0]]]]:
        CH[f] = [names[x] for x in ch]
FING = tuple(i for i in (1, 2, 3, 4) if i in CH)
if 0 not in CH or 1 not in CH or 2 not in CH or len(FING) < 3 or any(len(CH[i]) < 3 for i in CH):
    sys.exit(f'hand chains not found for side {args.side}: {CH}')
HAND = names[m.parent[ni[CH[2][0]]]]
TWIST = next((names[j] for j in m.joints if side_of(names[j]) == args.side and 'twist' in names[j].lower()
              and 'fore' in names[j].lower()), None)
NSIGN = 1.0 if args.side == 'R' else -1.0
ALL = [n for i in sorted(CH) for n in CH[i]]
print('RIG', args.side, 'hand', HAND, '| chains', CH, '| twist', TWIST, flush=True)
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
    if TWIST is None:
        return 0
    j_tw, j_hand = jn.index(TWIST), jn.index(HAND)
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
HOLD = {}  # the clips' holding pose of each finger joint (reference clip, t = 0), for --keep-motion
for i in sorted(CH):
    for n in CH[i]:
        j = ni[n]
        tr, q, sc = base.get(j, [x.copy() for x in m.rest[j]])
        HOLD[n] = quaternion_matrix(np.asarray(q, float))
        base[j] = [tr, m.rest[j][1].copy() if i in SOLVE else np.asarray(q, float), sc]
W = m.world(base)

# hand-region skin (dominant joint) and the inputs to re-skin it
hand_idx = {k for k, n in enumerate(jn) if n == HAND or n in ALL}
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
wrist = J(HAND)
mcp = np.array([J(CH[i][0]) for i in FING])
kn = mcp.mean(0)
fdir = unit(kn - wrist)
acr = mcp[0] - mcp[-1]
acr = unit(acr - fdir * (acr @ fdir))
nrm = NSIGN * np.cross(acr, fdir)  # palmar normal (a left hand mirrors it)

# 1. handle in world
prop = Glb(args.prop)
pnode = prop.json['nodes'][0]
P = prop.accessor(prop.json['meshes'][pnode['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
S = W[ni[args.socket]]
if args.near_hand > 0:
    Pw = P @ S[:3, :3].T + S[:3, 3]
    ch_pt = kn - fdir * args.channel_back / 100.0
    near = P[np.linalg.norm(Pw - ch_pt, axis=1) < args.near_hand]
    if len(near) < 8:
        sys.exit(f'--near-hand: only {len(near)} prop vertices near the palm channel')
    for _ in range(4):  # a sphere cuts the shaft's rings unevenly (centroid pulled toward the palm): whole rings
        c_ = near.mean(0)
        u_ = np.linalg.eigh(np.cov((near - c_).T))[1][:, -1]
        v_ = P - c_
        s_ = v_ @ u_
        r_ = np.linalg.norm(v_ - np.outer(s_, u_), axis=1)
        s_ch = (np.linalg.solve(S[:3, :3], ch_pt - S[:3, 3]) - c_) @ u_
        ring = (np.abs(s_ - s_ch) <= args.near_hand * 0.7) & (r_ <= args.near_hand)
        if ring.sum() < 8:
            break
        near = P[ring]
else:
    near = P[np.linalg.norm(P, axis=1) < args.near]
c_loc = near.mean(0)
u_loc = np.linalg.eigh(np.cov((near - c_loc).T))[1][:, -1]
if (u_loc[1] < 0) if args.near_hand <= 0 else ((S[:3, :3] @ u_loc) @ acr < 0):
    u_loc = -u_loc
C = S[:3, :3] @ c_loc + S[:3, 3]
A = unit(S[:3, :3] @ u_loc)
if args.virtual:  # a support hand's fist: a handle defined in the hand, across the palm (the prop is not used)
    A = unit(rot(nrm, np.radians(args.virtual_tilt)) @ acr)
    C = kn - fdir * args.channel_back / 100.0 + nrm * (R + 0.03)
    if not args.place:
        sys.exit('--virtual needs --place (the handle slides onto the palm skin)')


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
    palm = (domn == HAND) & (np.linalg.norm(X0 - kn, axis=1) < 0.07)
    side = unit(nrm - A * (nrm @ A))
    clear = 0.0
    for step in range(200):  # slide palmar (or back) until the palm skin clears the surface by palm_clear
        r, al = radial(X0[palm], newC)
        nr = np.abs(al - (kn - newC) @ A) < 0.05
        clear = r[nr].min() - R
        if abs(clear - args.palm_clear / 100.0) < 0.0005:
            break
        newC = newC + side * (args.palm_clear / 100.0 - clear) * 0.5
    if args.palm_shift:  # then into a measured pocket of the fist (the clearance above stops on the palm pads)
        newC = newC + side * args.palm_shift / 100.0
        r, al = radial(X0[palm], newC)
        nr = np.abs(al - (kn - newC) @ A) < 0.05
        clear = r[nr].min() - R
    delta = newC - C
    C = newC
    dl = np.linalg.inv(W[ni[HAND]][:3, :3]) @ delta  # hand-local offset (includes any hand scale)
    report['placement'] = {'delta_hand_frame_cm': {'fwd': round(float(delta @ fdir) * 100, 2),
                                                   'across': round(float(delta @ acr) * 100, 2),
                                                   'palmar': round(float(delta @ nrm) * 100, 2)},
                           'palm_clearance_cm': round(float(clear) * 100, 2)}
    print('PLACE', report['placement'], flush=True)
_Hinv = np.linalg.inv(W[ni[HAND]])
report['handle_hand_local'] = {'C': (_Hinv[:3, :3] @ C + _Hinv[:3, 3]).tolist(), 'A': unit(_Hinv[:3, :3] @ A).tolist(),
                               'radius_m': R}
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
E_far = unit(nrm - A * (nrm @ A))  # away from the palm across the handle (--enclose)
Wcur = W.copy()
angles = {}
prev_tree = None
for i in FING:
    if i not in SOLVE:  # kept as held: later fingers pack against it as it is
        prev_tree = cKDTree(skin(Wcur, np.isin(domn, CH[i])))
        continue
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

    def turns_of(a):
        Rs = rot(nrm, sp + a[0])
        return [rot(ax, a[1]) @ Rs, rot(ax, a[1] + a[2]) @ Rs, rot(ax, a[1] + a[2] + a[3]) @ Rs]

    def fcost(a):
        a1, a2, a3 = a[1:]
        Wf = pose_chain(Wcur, CH[i], turns_of(a))
        X = skin(Wf, fmask)
        r, al = radial(X)
        on = (al >= s0 - 0.005) & (al <= s1 + 0.005)
        c = 400.0 * float(np.sum(np.clip(R - r[on], 0, None) ** 2))  # no skin inside the handle
        for sk, th_ in zip(segs, thick):
            k = sk & on
            if k.any():
                c += (float(r[k].min()) - R - GAP) ** 2  # every phalanx touches
            if args.wrap and sk.any():  # its whole bone curls round the handle: mean skin radius R + gap + thickness
                c += (float(r[sk].mean()) - R - GAP - th_) ** 2
        if args.enclose and segs[1].any():  # the middle phalanx passes the far (palmar) side of the handle
            far = float((X[segs[1]].mean(0) - C) @ E_far)
            c += args.enclose_weight * max(0.0, R + GAP + 0.8 * thick[1] - far) ** 2
            # and the finger stays a curl: the middle and tip joints never bend backwards (opening a grafted fist
            # past straight made zigzag fingers), the tip bone taken from its skin centroid
            pj = [Wf[ni[n]][:3, 3] for n in CH[i]] + [X[segs[2]].mean(0) if segs[2].any() else Wf[ni[CH[i][2]]][:3, 3]]
            for k_ in (1, 2):
                d1, d2 = pj[k_] - pj[k_ - 1], pj[k_ + 1] - pj[k_]
                bend = np.arctan2(float(np.cross(d1, d2) @ ax), float(d1 @ d2))
                c += 0.05 * max(0.0, np.radians(5.0) - bend) ** 2
        if args.wrap_target > 0:  # the angle the finger covers round the handle axis (the L7 gate's wrap)
            near_ = (r < 0.035) & on
            if near_.sum() > 2:
                v_ = X[near_] - C
                ang = np.sort(np.degrees(np.arctan2(v_ @ E2, v_ @ E1)) % 360)
                wrap = 360 - float(np.diff(np.r_[ang, ang[0] + 360]).max())
            else:
                wrap = 0.0
            c += 1e-6 * max(0.0, args.wrap_target - wrap) ** 2
        if args.cover > 0:  # reward the angle the finger's joint chain turns round the handle axis (the gate's wrap,
            # lane F1): a closed fist, not a hook; every phalanx stays on the handle and only --cover-depth inside it
            pj = [Wf[ni[n]][:3, 3] for n in CH[i]]
            pj.append(pj[-1] + (pj[-1] - pj[-2]) * 0.8)
            seg = np.array([pj[k_] + (pj[k_ + 1] - pj[k_]) * t_ for k_ in range(len(pj) - 1)
                            for t_ in np.linspace(0, 1, 7)]) - C
            seg -= np.outer(seg @ ax, ax)
            ref = seg[0] / np.linalg.norm(seg[0])
            th_c = np.arctan2(np.cross(ref, seg) @ ax, seg @ ref)
            c -= args.cover * float(np.sum((np.diff(th_c) + np.pi) % (2 * np.pi) - np.pi))
            for sk in segs:
                if (sk & on).any():
                    c += args.cover * 5000.0 * max(0.0, float(r[sk & on].min()) - R - 0.003) ** 2
            c += 1e3 * max(0.0, float(np.clip(R - r[on], 0, None).max(initial=0)) - args.cover_depth / 100) ** 2
        c += 0.01 * max(0.0, a3 - a2 - np.radians(10)) ** 2
        c += args.balance * ((a2 - a1) ** 2 + (a3 - 0.7 * a2) ** 2)  # flex shared over the joints, as a fist does
        if pack:  # lie against the finger solved before it: proximal and middle phalanges touch it, never enter it
            dn = prev_tree.query(X)[0]
            for sk in segs[:2]:
                c += max(0.0, float(dn[sk].min()) - PACK) ** 2
            c += 100.0 * float(np.sum(np.clip(0.4 * PACK - dn, 0, None) ** 2))
            c += 1e-4 * a[0] ** 2
        return c

    op = args.open
    lo = np.radians([-30 if pack else 0, -20 - op, -op, -op])
    hi = np.radians([30 if pack else 0, 110, 110, 90])
    best = (1e9, None)
    for ds in np.radians(np.arange(-30, 31, 6) if pack else [0]):
        for a1 in np.radians(np.arange(-20 - op, 111, 10)):
            for a2 in np.radians(np.arange(-op, 111, 10)):
                for a3 in np.radians(np.arange(-op, 91, 10)):
                    c = fcost((ds, a1, a2, a3))
                    if c < best[0]:
                        best = (c, np.array([ds, a1, a2, a3]))
    step = np.radians(5.0)
    while step > np.radians(0.4):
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
        dn = prev_tree.query(skin(Wcur, np.isin(domn, CH[FING[FING.index(i) - 1]])))[0]
        angles[i]['to_previous_finger_cm'] = round(float(dn.min()) * 100, 2)
    print('finger', i, angles[i], flush=True)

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
    c += args.thumb_front * max(0.0, args.thumb_front_cos - float(unit(v) @ far_dir)) ** 2
    c += 4.0 * (max(0.0, s_band[0] - 0.01 - sc[0]) ** 2 + max(0.0, sc[0] - s_band[1] - 0.01) ** 2)
    c += 1e-5 * float(prm[:3] @ prm[:3])
    lo_flex = np.radians(args.thumb_min_flex)
    c += 10 * float(np.sum(np.clip(lo_flex - prm[3:], 0, None) ** 2 + np.clip(prm[3:] - np.radians(90), 0, None) ** 2))
    return c


if 0 in SOLVE:
    best = None
    rng = np.random.default_rng(7)
    starts = [np.r_[np.zeros(3), np.full(2, max(0.0, np.radians(args.thumb_min_flex)))]]
    starts += [np.r_[rng.normal(0, 0.7, 3), rng.uniform(0, 1.2, 2)] for _ in range(11)]
    for x0 in starts:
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
for i in sorted(k for k in CH if k in SOLVE):
    for n in CH[i]:
        parent = names[m.parent[ni[n]]]
        local[n] = matrix_quaternion(Rn(Wcur, parent).T @ Rn(Wcur, n))

# check: rebuild the finger subtree from the local rotations and measure the skin
Wn = W.copy()
for n in ALL:
    j = ni[n]
    M = np.eye(4)
    M[:3, :3] = quaternion_matrix(local[n] if n in local else np.asarray(base[j][1], float)) * \
        np.asarray(base[j][2])[None, :]
    M[:3, 3] = base[j][0]
    Wn[j] = Wn[m.parent[j]] @ M
X1 = skin(Wn)
report['rebuild_joint_dev_mm'] = {n: round(float(np.linalg.norm(Wn[ni[n]][:3, 3] - Wcur[ni[n]][:3, 3])) * 1000, 2)
                                  for n in ALL}
print('rebuild joint deviation mm', report['rebuild_joint_dev_mm'], flush=True)
check = {}
for i in sorted(CH):
    k = np.isin(domn, CH[i])
    r, al = radial(X1[k])
    on = (al >= s0 - 0.01) & (al <= s1 + 0.01)
    check[i] = round(float((r[on] - R).min()) * 100, 2) if on.any() else None
r, al = radial(X1[domn == HAND])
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
if args.place and not args.virtual:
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
changed = 0
socket_keys = []
for an in doc.get('animations', []):
    for ch in an['channels']:
        node = ch['target']['node']
        path = ch['target']['path']
        smp = an['samplers'][ch['sampler']]
        if names[node] in local and path == 'rotation':
            if args.keep_motion:  # the clip's own finger motion away from its holding pose, on top of the fist
                old = g.accessor(smp['output']).astype(float)
                Mf = quaternion_matrix(np.asarray(local[names[node]], float))
                Mh = HOLD[names[node]]
                vals = np.array([matrix_quaternion(Mf @ Mh.T @ quaternion_matrix(q)) for q in old])
                vals[np.einsum('ij,ij->i', vals, np.tile(local[names[node]], (len(vals), 1))) < 0] *= -1
            else:
                vals = np.tile(local[names[node]], (doc['accessors'][smp['output']]['count'], 1))
        elif node == sock and path == 'translation' and args.place and not args.virtual:
            old = g.accessor(smp['output']).astype(float)
            socket_keys.append(float(np.abs(old - t_old).max()))
            vals = old + dl
        else:
            continue
        if uses[smp['output']] == 1:
            overwrite(smp['output'], vals)
        else:  # a shared output (constant keys reused by several channels): give this channel its own sampler
            an['samplers'].append({'input': smp['input'], 'output': g.append_accessor(vals, 'VEC4' if path ==
                                   'rotation' else 'VEC3'), 'interpolation': smp.get('interpolation', 'LINEAR')})
            ch['sampler'] = len(an['samplers']) - 1
        changed += 1
report['channels_written'] = changed
if socket_keys:
    report['socket_keys_max_dev_from_rest_m'] = max(socket_keys)
g.write(args.out)
Path(args.out + '.fist.json').write_text(json.dumps(report, indent=1))
print('WROTE', args.out, changed, 'channels', flush=True)
