#!/usr/bin/env python3
"""Tiers B and C banners (0 credits): adds the two cloth banners to the runtime body GLB (after its LODs and shadow
feet) as skinned primitives on every LOD and shadow mesh, with their own bones and a cloth simulation baked into
every clip.

Bones: per banner three chains (inner, middle, outer column) of six bones (Banner_<L|R><c>_<k>, bc_common.CHAIN_B),
the chain roots children of Socket_Back at the rod (bc_common.banner_frame); rest world rotation identity, so a bone's
world matrix is [R | chain point] and its inverse bind a translation.

Simulation in Socket_Back's rest frame (per side 3 x 7 points, verlet, SUB substeps per 24 fps key, DAMP velocity
damping): the top points are fixed; each step blends a world-frame verlet step (full inertia of the torso's motion)
with a socket-frame one by INERTIA, so the banners mostly follow the torso and sway gently; world gravity; a pull
(STIFF) toward the rest shape, LOCK of it in the socket's own frame and the rest hung from the top points in the
socket's heading-only frame (plumb when he leans), all of it in the socket's frame as the torso tilts past 30-70
degrees (the death fall); exact segment lengths along the chains, neighbour chains kept between 0.9 and 1.08 of their
rest spacing, points two apart down a chain at least BEND of their rest distance; collisions last: the points, three samples on every chain segment and samples between neighbour chains
stay MARGIN behind the body and the rigid back part (a back-depth field of the posed LOD0 body, cape included, and the
attachment, per key, interpolated), the points above the floor (FLOOR), then the chains re-lengthened with the cap
(lengths_collide). A gentle wind (WIND m/s^2, period near 3 s, a whole number of periods per loop) sways them.
Loops (Standing, Walking, Running, Jog) run four cycles and keep the last, with the remaining seam spread over the
cycle; one-shots settle from the rest shape on their first pose (pre-roll PRE s); then a Gaussian over the keys
(SMOOTH) and the collisions once more at every key; when he lies the pull's target is the rest shape laid onto his
back (drape) and the inertia is calmed (LIE_CALM; Death runs at DEATH_INERTIA, DEATH_STIFF, the whole pull in the socket's frame); Death's last SETTLE_KEYS keys ease into the state settled on its last pose for SETTLE_S, which Dead
holds. Each chain bone is aimed at the
next point (twist from the neighbour chains) and keyed on every key of the clip.

Meshes: bc_common.banner_mesh per LOD level (LEVELS), tier C's hem profile, one material per tier (variants rob_b,
rob_c, the body's own variant order), base colour only (banner_<tier>_basecolor.png), metal 0, specular 0.
Usage: banner_add.py <in glb> <out glb> <layout json> <prop dir> <attachment glb (joint space)> [report json]"""
import sys, os, json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import bc_common as bc
from glb import Glb
import glb_pose
from glb_pose import Model, quaternion_matrix, matrix_quaternion

SRC, DST, LAYOUT, PROPDIR, ATTACH = sys.argv[1:6]
REPORT = sys.argv[6] if len(sys.argv) > 6 else None
SUB, DAMP, STIFF, MARGIN, FLOOR, PRE, ITERS = 8, 0.985, 0.012, 0.03, 0.055, 1.5, 4
INERTIA = 0.2                          # share of the world-frame (inertial) step; the rest follows the socket
DEATH_INERTIA = 0.03                   # the fall: almost no inertia (the banners do not whip over his head),
DEATH_STIFF = 4.0                      # the pull DEATH_STIFF times stronger and all of it in the socket's frame
LIE_CALM = 0.7                         # share of the inertia dropped when the torso lies (no whip over the head)
SETTLE_S, SETTLE_KEYS = 1.5, 8         # Dead: Death's last pose held this long; Death's last keys blend into it
BEND = 0.85                            # bending limit: points two apart keep this share of their rest distance
SMOOTH = 1.0                           # Gaussian sigma over the keys against pops
LOCK = 0.5                             # share of the rest-shape pull taken in the socket's frame (rods are rigid)
WIND_DIR = np.array([0.15, 0.0, -1.0]) / np.linalg.norm([0.15, 0.0, -1.0])   # socket frame, mostly backward
WIND, WIND_PERIOD = 0.35, 3.0
WIND_STATE = {'period': WIND_PERIOD, 'inertia': 0.2, 'lock': 0.5, 'stiff': 1.0}   # per clip settings
LOOPS = ('Standing', 'Walking', 'Running', 'Jog')
LEVELS = [(16, 14, 64), (8, 8, 32), (4, 5, 16), (3, 3, 8)]
CELL, X0, X1, Y0, Y1 = 0.03, -0.9, 0.9, -0.3, 2.3

L = json.load(open(LAYOUT))
prop = json.load(open(os.path.join(PROPDIR, 'prop.json')))
hem_prof = prop['banners']['c']['px_back']['hem_profile']
G = Glb(SRC)
d = G.doc
names = [n.get('name') for n in d['nodes']]
sbi = names.index('Socket_Back')
# the pose model reads its own copy of the input (body skin, base clips); the banner bones are added to G only
model = Model(glb_pose.Glb(Path(SRC)))
rest_world = model.world({})
W_sb_rest = rest_world[sbi]


def trs(t, q=(0.0, 0.0, 0.0, 1.0)):
    M = np.eye(4)
    M[:3, :3] = quaternion_matrix(np.asarray(q, float))
    M[:3, 3] = t
    return M


# ------------------------------------------------------------------ bones
SIDES = ('L', 'R')
NC, NK = len(bc.CHAIN_A), len(bc.CHAIN_B)
chains = {s: bc.b2g(bc.chain_points(L, s, hem_prof)) for s in SIDES}      # (NC, NK, 3) glTF
skin = d['skins'][0]
ibm_acc = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4)       # stored column-major: transpose = matrix
ibm_sb = ibm_acc[[names[j] for j in skin['joints']].index('Socket_Back')].T
bone_nodes, bone_rest = {}, {}
new_ibms = []
for s in SIDES:
    for c in range(NC):
        parent, parent_world = sbi, W_sb_rest
        for k in range(NK - 1):
            P = chains[s][c, k]
            if k == 0:
                M = np.linalg.inv(W_sb_rest) @ trs(P)
                U, _, Vt = np.linalg.svd(M[:3, :3])
                q = matrix_quaternion(U @ Vt)
                node = {'name': f'Banner_{s}{c}_{k}', 'translation': M[:3, 3].tolist(), 'rotation': q.tolist()}
                local = trs(M[:3, 3], q)
            else:
                node = {'name': f'Banner_{s}{c}_{k}', 'translation': (P - chains[s][c, k - 1]).tolist()}
                local = trs(P - chains[s][c, k - 1])
            d['nodes'].append(node)
            ni = len(d['nodes']) - 1
            d['nodes'][parent].setdefault('children', []).append(ni)
            bone_nodes[(s, c, k)] = ni
            world = parent_world @ local
            bone_rest[(s, c, k)] = world
            new_ibms.append(np.linalg.inv(world))
            parent, parent_world = ni, world
            skin['joints'].append(ni)
all_ibm = np.concatenate([np.transpose(ibm_acc, (0, 2, 1)), np.array(new_ibms)], 0)    # matrices
G.set_accessor(skin['inverseBindMatrices'], np.transpose(all_ibm, (0, 2, 1)).reshape(-1, 16))
joint_of = {key: skin['joints'].index(ni) for key, ni in bone_nodes.items()}
print('BONES', len(bone_nodes), 'joints now', len(skin['joints']))
rest_dev = max(float(np.abs(w[:3, :3] - np.eye(3)).max()) for w in bone_rest.values())
pos_dev = max(float(np.abs(bone_rest[(s, c, k)][:3, 3] - chains[s][c, k]).max())
              for s in SIDES for c in range(NC) for k in range(NK - 1))
print('rest rotation deviation from identity', round(rest_dev, 6), 'position', round(pos_dev, 6))

# ------------------------------------------------------------------ collision field
att = glb_pose.Glb(Path(ATTACH))
amodel_pos = att.accessor(att.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
att_rest = (np.linalg.inv(ibm_sb) @ np.c_[amodel_pos, np.ones(len(amodel_pos))].T).T[:, :3]   # model (bind) space
nx, ny = int((X1 - X0) / CELL) + 1, int((Y1 - Y0) / CELL) + 1


def field(points_rest):
    """Back-depth field: per (x, y) cell of the socket's rest frame the smallest z (glTF -z is back) of the points."""
    f = np.full((nx, ny), np.inf)
    ix = np.clip(((points_rest[:, 0] - X0) / CELL).astype(int), 0, nx - 1)
    iy = np.clip(((points_rest[:, 1] - Y0) / CELL).astype(int), 0, ny - 1)
    np.minimum.at(f, (ix, iy), points_rest[:, 2])
    return ndimage.minimum_filter(f, size=3, mode='nearest')


def lookup(f, q):
    ix = np.clip(((q[..., 0] - X0) / CELL).astype(int), 0, nx - 1)
    iy = np.clip(((q[..., 1] - Y0) / CELL).astype(int), 0, ny - 1)
    return f[ix, iy]


cache = {}


def pose(clip, t):
    key = (clip, round(float(t), 5))
    if key not in cache:
        w = model.world(model.sample(clip, float(t)))
        S = w[sbi] @ np.linalg.inv(W_sb_rest)
        body = model.skinned_positions(w)[0][0]
        Si = np.linalg.inv(S)
        qb = body @ Si[:3, :3].T + Si[:3, 3]
        f = field(np.concatenate([qb, att_rest]))
        cache[key] = (S, f)
    return cache[key]


# ------------------------------------------------------------------ simulation
REST = {s: chains[s] for s in SIDES}
SEG = {s: np.linalg.norm(np.diff(chains[s], axis=1), axis=2) for s in SIDES}            # (NC, NK-1)
SPAN = {s: np.linalg.norm(np.diff(chains[s], axis=0), axis=2) for s in SIDES}           # (NC-1, NK)
gvec = np.array([0.0, -9.81, 0.0])


def interp_pose(clip, times, t):
    i = int(np.searchsorted(times, t, side='right')) - 1
    i = min(max(i, 0), len(times) - 1)
    j = min(i + 1, len(times) - 1)
    Sa, fa = pose(clip, times[i])
    Sb, fb = pose(clip, times[j])
    u = 0.0 if j == i else (t - times[i]) / (times[j] - times[i])
    # rigid blend: translation linear, rotation slerp
    qa, qb2 = matrix_quaternion(Sa[:3, :3]), matrix_quaternion(Sb[:3, :3])
    S = np.eye(4)
    S[:3, :3] = quaternion_matrix(glb_pose.slerp(qa, qb2, u))
    S[:3, 3] = (1 - u) * Sa[:3, 3] + u * Sb[:3, 3]
    f = np.where(np.isfinite(fa) & np.isfinite(fb), (1 - u) * fa + u * fb, np.minimum(fa, fb))
    return S, f


def tilt_blend(S):
    up = S[:3, :3] @ np.array([0.0, 1.0, 0.0])
    ang = math.degrees(math.acos(np.clip(up[1], -1, 1)))
    x = np.clip((ang - 30.0) / 40.0, 0, 1)
    return x * x * (3 - 2 * x)


def yaw_matrix(S):
    fwd = S[:3, :3] @ np.array([0.0, 0.0, 1.0])
    th = math.atan2(fwd[0], fwd[2])
    c, s_ = math.cos(th), math.sin(th)
    return np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]])


def to_world(S, X):
    return X @ S[:3, :3].T + S[:3, 3]


def to_local(S, Xw):
    Si = np.linalg.inv(S)
    return Xw @ Si[:3, :3].T + Si[:3, 3]


def collide(X, f, Snew):
    """Points and chain segment samples MARGIN behind the back surface (local frame), points above the floor."""
    zmax = lookup(f, X) - MARGIN
    X[..., 2] = np.where(np.isfinite(zmax), np.minimum(X[..., 2], zmax), X[..., 2])
    for u in (0.25, 0.5, 0.75):
        M = X[:, :-1] + u * (X[:, 1:] - X[:, :-1])
        ex = M[..., 2] - (lookup(f, M) - MARGIN)
        ex = np.where(np.isfinite(ex), np.maximum(ex, 0.0), 0.0)
        X[:, 1:, 2] -= ex
        X[:, 1:-1, 2] -= ex[:, 1:]
    # between neighbour columns (the cloth between two chains): on the point rows (the fixed top row excepted) and on
    # the segment midpoints (pushing the segment's lower points)
    for v in (0.25, 0.5, 0.75):
        M = X[:-1, 1:] + v * (X[1:, 1:] - X[:-1, 1:])
        ex = M[..., 2] - (lookup(f, M) - MARGIN)
        ex = np.where(np.isfinite(ex), np.maximum(ex, 0.0), 0.0)
        X[:-1, 1:, 2] -= ex
        X[1:, 1:, 2] -= ex
        Xm = 0.5 * (X[:, :-1] + X[:, 1:])
        M = Xm[:-1] + v * (Xm[1:] - Xm[:-1])
        ex = M[..., 2] - (lookup(f, M) - MARGIN)
        ex = np.where(np.isfinite(ex), np.maximum(ex, 0.0), 0.0)
        X[:-1, 1:, 2] -= ex
        X[1:, 1:, 2] -= ex
    Xw = to_world(Snew, X)
    if (Xw[..., 1] < FLOOR).any():
        Xw[..., 1] = np.maximum(Xw[..., 1], FLOOR)
        X = to_local(Snew, Xw)
    return X


def lengths_collide(X, seg, f, S):
    """Down each chain: exact segment length, the lower point kept MARGIN behind the back surface and above FLOOR
    (S: the socket's motion; three rounds of cap and re-length per segment), so the chain the bones rebuild from rest lengths is the collided one."""
    for k in range(1, NK):
        for _ in range(3):
            dv = X[:, k] - X[:, k - 1]
            X[:, k] = X[:, k - 1] + dv / np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-9) * seg[:, k - 1:k]
            zmax = lookup(f, X[:, k]) - MARGIN
            X[:, k, 2] = np.where(np.isfinite(zmax), np.minimum(X[:, k, 2], zmax), X[:, k, 2])
            w = to_world(S, X[:, k])
            if (w[:, 1] < FLOOR).any():
                w[:, 1] = np.maximum(w[:, 1], FLOOR)
                X[:, k] = to_local(S, w)
        dv = X[:, k] - X[:, k - 1]
        X[:, k] = X[:, k - 1] + dv / np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-9) * seg[:, k - 1:k]
    return X


def step(state, Sp, S, Sn, f, t_abs, dt):
    """One substep for both banners. state: {side: (X, Xprev)} points in the socket's rest frame (glTF model space
    of the rest pose); Sp, S, Sn: the socket's motion (current world = S x rest) at t - dt, t, t + dt. The new
    position blends a world-frame verlet step (full inertia) with a socket-frame one (none) by INERTIA."""
    Rn = Sn[:3, :3]
    blend = tilt_blend(Sn)
    Ry = yaw_matrix(Sn)
    g_local = gvec @ Rn                                   # world gravity in the socket frame (row vectors)
    wind = WIND * math.sin(2 * math.pi * t_abs / WIND_STATE['period']) * WIND_DIR
    out = {}
    for s in SIDES:
        X, Xp = state[s]
        R = REST[s]
        top = R[:, 0]
        tgt_yaw = top[:, None, :] + ((R - R[:, :1]) @ Ry.T) @ Rn
        lock = WIND_STATE['lock'] + (1 - WIND_STATE['lock']) * blend
        tgt = (1 - lock) * tgt_yaw + lock * R
        if blend > 0:
            # lying: the rest shape laid onto his back (each point moved along the socket's front axis onto the
            # back surface, MARGIN off it), so the banners drape instead of floating at their standing offset
            zf = lookup(f, tgt) - MARGIN - 0.005
            drape = tgt.copy()
            drape[..., 2] = np.where(np.isfinite(zf), zf, tgt[..., 2])
            drape[:, 0] = top
            tgt = (1 - blend) * tgt + blend * drape
        inertia = WIND_STATE['inertia'] * (1 - LIE_CALM * blend)
        Xw = to_world(S, X)
        Xwp = to_world(Sp, Xp)
        cand_w = to_local(Sn, Xw + DAMP * (Xw - Xwp) + gvec * dt * dt)
        cand_l = X + DAMP * (X - Xp) + g_local * dt * dt
        Xn = inertia * cand_w + (1 - inertia) * cand_l + wind * dt * dt
        Xn += STIFF * WIND_STATE['stiff'] * (tgt - Xn)
        Xn[:, 0] = top
        for _ in range(ITERS):
            for k in range(1, NK):
                dv = Xn[:, k] - Xn[:, k - 1]
                ln = np.linalg.norm(dv, axis=1, keepdims=True)
                Xn[:, k] = Xn[:, k - 1] + dv / np.maximum(ln, 1e-9) * SEG[s][:, k - 1:k]
            for c in range(NC - 1):
                dv = Xn[c + 1, 1:] - Xn[c, 1:]
                ln = np.linalg.norm(dv, axis=1)
                want = np.clip(ln, 0.9 * SPAN[s][c, 1:], 1.08 * SPAN[s][c, 1:])
                corr = (ln - want)[:, None] * dv / np.maximum(ln, 1e-9)[:, None] * 0.5
                Xn[c, 1:] += corr
                Xn[c + 1, 1:] -= corr
            # bending: points two apart down a chain no closer than BEND of their rest distance (no sharp folds)
            for k in range(2, NK):
                dv = Xn[:, k] - Xn[:, k - 2]
                ln = np.linalg.norm(dv, axis=1)
                rest2 = SEG[s][:, k - 2] + SEG[s][:, k - 1]
                short = np.maximum(BEND * rest2 - ln, 0.0)
                push = (short / np.maximum(ln, 1e-9))[:, None] * dv
                Xn[:, k] += push * (1.0 if k == 2 else 0.5)
                if k > 2:
                    Xn[:, k - 2] -= push * 0.5
            Xn = collide(Xn, f, Sn)
            Xn[:, 0] = top
        Xn = lengths_collide(Xn, SEG[s], f, Sn)
        out[s] = (Xn, X)
    return out


def rest_state():
    return {s: (REST[s].copy(), REST[s].copy()) for s in SIDES}


def run(clip, times, state, t0_abs, record=True):
    """Simulates over the clip's keys (SUB substeps per key interval); returns the state and the per-key points."""
    keys = [{s: state[s][0].copy() for s in SIDES}] if record else []
    t_abs = t0_abs
    dt = (times[1] - times[0]) / SUB if len(times) > 1 else 1.0 / (24 * SUB)
    tt_list = [times[0]]
    for i in range(1, len(times)):
        h = (times[i] - times[i - 1]) / SUB
        tt_list += [times[i - 1] + (j + 1) * h for j in range(SUB)]
    Ss = [interp_pose(clip, times, tt) for tt in tt_list]
    Sprev = Ss[0][0]
    n = 0
    for i in range(1, len(times)):
        for j in range(SUB):
            n += 1
            S, Sn = Ss[n - 1][0], Ss[n][0]
            h = tt_list[n] - tt_list[n - 1]
            t_abs += h
            state = step(state, Sprev, S, Sn, Ss[n][1], t_abs, h)
            Sprev = S
        if record:
            keys.append({s: state[s][0].copy() for s in SIDES})
    return state, keys, t_abs


def hold(clip, t, state, seconds, t_abs):
    S, f = pose(clip, t)
    dt = 1.0 / (24 * SUB)
    for _ in range(int(seconds * 24 * SUB)):
        t_abs += dt
        state = step(state, S, S, S, f, t_abs, dt)
    return state, t_abs


def frames(R0):
    """Per bone (c, k) the frame [lateral, along, normal] of chain points R0 (NC, NK, 3)."""
    F = np.zeros((NC, NK - 1, 3, 3))
    for c in range(NC):
        lo, hi = max(c - 1, 0), min(c + 1, NC - 1)
        for k in range(NK - 1):
            dv = R0[c, k + 1] - R0[c, k]
            dv /= np.linalg.norm(dv)
            lat = (R0[hi, k] + R0[hi, k + 1]) - (R0[lo, k] + R0[lo, k + 1])
            lat -= dv * np.dot(lat, dv)
            lat /= max(np.linalg.norm(lat), 1e-9)
            F[c, k] = np.stack([lat, dv, np.cross(lat, dv)], 1)
    return F


FREST = {s: frames(REST[s]) for s in SIDES}
report = {}
anim_by_name = {a['name']: a for a in d['animations']}
order = ['Standing'] + [a['name'] for a in d['animations'] if a['name'] not in ('Standing', 'Dead')] + ['Dead']
death_end = None
sim_keys = {}
for clip in order:
    an = anim_by_name[clip]
    times = np.array(model.clip_times(clip))
    dur = float(times[-1])
    WIND_STATE['period'] = dur / max(1, round(dur / WIND_PERIOD)) if clip in LOOPS else WIND_PERIOD
    WIND_STATE['inertia'] = DEATH_INERTIA if clip == 'Death' else INERTIA
    WIND_STATE['lock'] = 1.0 if clip == 'Death' else LOCK          # the fall: the banners keep to his back
    WIND_STATE['stiff'] = DEATH_STIFF if clip == 'Death' else 1.0
    S0, _ = pose(clip, times[0])
    if clip == 'Dead':
        keys = [{s: death_end[s].copy() for s in SIDES} for _ in times]   # Death's last key: no pop into Dead
    else:
        state, _ = hold(clip, times[0], rest_state(), PRE, 0.0)
        t_abs = 0.0
        if clip in LOOPS:
            for cyc in range(3):
                state, _, t_abs = run(clip, times, state, t_abs, record=False)
            state, keys, t_abs = run(clip, times, state, t_abs)
            seam = {s: keys[0][s] - keys[-1][s] for s in SIDES}
            for i, t in enumerate(times):
                fk = pose(clip, t)
                for s in SIDES:
                    keys[i][s] = collide(keys[i][s] + (t / dur) * seam[s], fk[1], fk[0])
                    keys[i][s][:, 0] = REST[s][:, 0]
                    keys[i][s] = lengths_collide(keys[i][s], SEG[s], fk[1], fk[0])
            report.setdefault(clip, {})['seam_cm'] = round(float(max(np.abs(seam[s]).max() for s in SIDES)) * 100, 2)
        else:
            state, keys, t_abs = run(clip, times, state, t_abs)
        # pops: Gaussian over the keys (SMOOTH keys; wrapping on loops, the first key kept on one-shots so they start
        # from the settled hang), then the collisions and the exact lengths again
        if SMOOTH > 0 and len(times) > 3:
            for s in SIDES:
                A = np.array([keys[i][s] for i in range(len(times))])
                if clip in LOOPS:
                    Asm = np.concatenate([ndimage.gaussian_filter1d(A[:-1], SMOOTH, axis=0, mode='wrap'), A[:1] * 0], 0)
                    Asm[-1] = Asm[0]
                else:
                    Asm = ndimage.gaussian_filter1d(A, SMOOTH, axis=0, mode='nearest')
                    Asm[0] = A[0]
                for i, t in enumerate(times):
                    fk = pose(clip, t)
                    X = collide(Asm[i].copy(), fk[1], fk[0])
                    X[:, 0] = REST[s][:, 0]
                    keys[i][s] = lengths_collide(X, SEG[s], fk[1], fk[0])
        if clip == 'Death':
            # Dead: the banners settled on Death's last pose; Death's last keys ease into that state
            last = {s: (keys[-1][s].copy(), keys[-1][s].copy()) for s in SIDES}
            settled, _ = hold(clip, times[-1], last, SETTLE_S, 0.0)
            fk = pose(clip, times[-1])
            nk = min(SETTLE_KEYS, len(times) - 1)
            for j in range(nk):
                i = len(times) - nk + j
                wgt = (j + 1) / nk
                wgt = wgt * wgt * (3 - 2 * wgt)
                fi = pose(clip, times[i])
                for s in SIDES:
                    X = collide((1 - wgt) * keys[i][s] + wgt * settled[s][0], fi[1], fi[0])
                    X[:, 0] = REST[s][:, 0]
                    keys[i][s] = lengths_collide(X, SEG[s], fi[1], fi[0])
            death_end = {s: keys[-1][s] for s in SIDES}
    # keys -> rotation channels. The keys are in the socket's rest frame, so the rotation of bone (c, k) in that
    # frame is its frame now x its rest frame^T (rest rotation identity); a root's local rotation is then
    # W_sb_rest^T x that (its parent Socket_Back carries the socket's motion), the others' the previous bone's^T x it
    Rsb = W_sb_rest[:3, :3] / np.linalg.norm(W_sb_rest[:3, :3], axis=0)
    Fk = [{s: frames(keys[i][s]) for s in SIDES} for i in range(len(times))]
    for s in SIDES:
        for c in range(NC):
            for k in range(NK - 1):
                Q = np.zeros((len(times), 4))
                for i in range(len(times)):
                    Rw = Fk[i][s][c, k] @ FREST[s][c, k].T
                    if k == 0:
                        Rp = Rsb
                    else:
                        Rp = Fk[i][s][c, k - 1] @ FREST[s][c, k - 1].T
                    q = matrix_quaternion(Rp.T @ Rw)
                    if i and np.dot(q, Q[i - 1]) < 0:
                        q = -q
                    Q[i] = q
                ti = bc.add_accessor(G, times.astype(np.float32), 'SCALAR')
                to = bc.add_accessor(G, Q.astype(np.float32), 'VEC4')
                an['samplers'].append({'input': ti, 'output': to, 'interpolation': 'LINEAR'})
                an['channels'].append({'sampler': len(an['samplers']) - 1,
                                       'target': {'node': bone_nodes[(s, c, k)], 'path': 'rotation'}})
    # stats: hem motion against the socket, largest key-to-key hem step, lowest point in the world
    hem = np.array([[keys[i][s][:, -1] for s in SIDES] for i in range(len(times))])
    rng = hem.max(0) - hem.min(0)
    stepmax = float(np.linalg.norm(np.diff(hem, axis=0), axis=-1).max()) if len(times) > 1 else 0.0
    low = float(min(to_world(pose(clip, t)[0], keys[i][s])[..., 1].min() for i, t in enumerate(times) for s in SIDES))
    report.setdefault(clip, {})['hem_key_step_cm'] = round(stepmax * 100, 1)
    report.setdefault(clip, {}).update({'hem_travel_cm': round(float(np.linalg.norm(rng, axis=-1).max()) * 100, 1),
                                        'lowest_chain_point_m': round(low, 3), 'keys': len(times)})
    print('SIM', clip, json.dumps(report[clip]))
    sim_keys[clip] = np.array([[keys[i][s] for s in SIDES] for i in range(len(times))])

# ------------------------------------------------------------------ meshes on every LOD and shadow mesh
variants = [v['name'] for v in d.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
mats = {}
for tier in ('b', 'c'):
    ti = bc.add_texture(G, Image.open(os.path.join(PROPDIR, f'banner_{tier}_basecolor.png')).convert('RGB'),
                        f'rob_{tier}_banner_basecolor')
    d['materials'].append({'name': f'Rob_{tier.upper()}_Banner', 'pbrMetallicRoughness': {
        'baseColorTexture': {'index': ti}, 'metallicFactor': 0, 'roughnessFactor': 0.85},
        'extras': {'openyamm_specular': 0}})
    mats[tier] = len(d['materials']) - 1
lod0 = next(m for m in d['meshes'] if 'openyamm_lods' in (m.get('extras') or {}))
lod_meshes = [lod0] + [d['meshes'][i] for i in lod0['extras']['openyamm_lods']]
shadow_meshes = [d['meshes'][i] for i in lod0['extras']['openyamm_shadow_lods']]
tri_counts = []
for level, (na, nb, nh) in enumerate(LEVELS):
    parts = []
    for s, cols in (('L', (0, 1)), ('R', (2, 3))):
        m = bc.banner_mesh(L, s, hem_prof, na, nb, nh, cols)
        jl = m['joints']
        jj = np.vectorize(lambda b: joint_of[(s, b // (NK - 1), b % (NK - 1))])(jl)
        parts.append((bc.b2g(m['positions']), bc.b2g(m['normals']), m['uvs'], m['triangles'], jj, m['weights']))
    off = 0
    Pp, Nn, UVv, Tt, Jj, Ww = [], [], [], [], [], []
    for p, n, uv, t, j, w in parts:
        Pp.append(p); Nn.append(n); UVv.append(uv); Tt.append(t + off); Jj.append(j); Ww.append(w); off += len(p)
    prim = bc.add_primitive_arrays(G, np.concatenate(Pp), np.concatenate(Nn), np.concatenate(UVv), np.concatenate(Tt),
                                   np.concatenate(Jj).astype(np.uint16), np.concatenate(Ww))
    prim['material'] = mats['b']
    if variants:
        prim['extensions'] = {'KHR_materials_variants': {'mappings': [
            {'material': mats[t], 'variants': [variants.index(f'rob_{t}')]} for t in ('b', 'c')]}}
    tri_counts.append(int(sum(len(t) for t in Tt)))
    lod_meshes[level]['primitives'].append(prim)
    shadow_meshes[level]['primitives'].append(json.loads(json.dumps(prim)))
print('BANNER triangles per LOD', tri_counts)
G.save(DST)
report['banner_triangles'] = tri_counts
if REPORT:
    json.dump(report, open(REPORT, 'w'), indent=1)
    np.savez_compressed(REPORT.replace('.json', '_keys.npz'), **sim_keys)   # (keys, side, column, point, 3) socket frame
print('WROTE', DST)
