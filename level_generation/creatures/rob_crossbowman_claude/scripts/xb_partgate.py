#!/usr/bin/env python3
"""Crossbowman (lane L6b): rigid parts against the body, every clip at 30 fps (the brief's shield-vs-body gate, and
the same for the helmets and C's plates). LOD0 body primitives (body and head set; pieces removed or hidden by
xb_hide.py left out), skinned with glb_pose; each frame the vertices are taken into the part's joint space and back to
that joint's bind pose (where the part was built), so the part stands still and the body moves round it.

- shells (helmets, plates; closed solids, xb_parts.py work/l6b/parts/<part>.npz): seen from the shell's centre
  (helmets: on the head axis 3 cm above the rim; plates: the shoulder joint), rays on a 48 x 96 grid give its inner
  and outer radius per direction. Body vertices under the shell at bind pose (within 4 cm inside its inner radius)
  must stay under its outer radius: per frame the largest excess is the poke-through. C's plates (xb_plates.py: sheets
  round an axis over the shoulder, fit.json axis_start / axis_dir) are seen from that axis instead: rays square to it
  on a grid of distance along it and angle round it, body vertices compared at their own (u, v).
- the shield (xb_shield.py, constants read from its source): per frame, body vertices within the kite outline (its
  x, y) that lie behind its body-side face (z below it, the shield hangs at -z): the depth behind it.
PASS: every value <= 0.3 cm. Usage: xb_partgate.py <body glb> [--clips A,B] [--parts helm_a,shield_b,...]
Writes work/l6b/partgate.json."""
import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree, Delaunay

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
import xb_retarget as xr  # noqa: E402
from l6_head_split import dump_pieces  # noqa: E402

gp = xr.gp
LIMIT = 0.003
args = sys.argv[1:]
clips = args[args.index('--clips') + 1].split(',') if '--clips' in args else \
    ['Standing', 'Walking', 'Running', 'Attack', 'Hit', 'Death', 'Dead', 'Fidget']
parts = args[args.index('--parts') + 1].split(',') if '--parts' in args else \
    ['helm_a', 'helm_b', 'helm_c', 'pltop_l', 'pltop_r', 'shield_b']
TIER = {'helm_a': 'a', 'helm_b': 'b', 'helm_c': 'c', 'pldr_l': 'c', 'pldr_r': 'c', 'pltop_l': 'c', 'pltop_r': 'c',
        'shield_b': 'b'}
m = gp.Model(gp.Glb(args[0]))
on = xr.names(m)
# the shield's joint: Socket_Shield (corpse_fix.py's socket under B_Spine2, identity rest, Spine2's bind; it settles the
# shield on the back in Death and Dead) where the build has it, else B_Spine2
SHIELD_JOINT = 'Socket_Shield' if 'Socket_Shield' in on else 'B_Spine2'
J = np.asarray(m.joints)
fit = json.load(open(HERE / 'work' / 'l6b' / 'parts' / 'fit.json'))

# body vertices of LOD0 (primitives 0 and 1 of mesh 0 before the split; after xb_hide.py the split primitives are
# further primitives of the same mesh: take every primitive of the LOD0 mesh and drop the removed / hidden pieces by
# position against the dump)
d = dict(np.load(HERE / 'work' / 'lod0_before.npz'))
pid = dump_pieces(d)
REMOVE = {7, 5, 18, 14, 1}
QUIVER = {6, 11, 16, 17, 19, 20, 21, 22, 23}
vp = np.zeros(len(d['pos']), int) - 1
for k, tri in enumerate(d['tri']):
    vp[tri] = pid[k]
dtree = cKDTree(d['pos'])
lod0 = [k for k, pr in enumerate(m.primitives) if pr.get('mesh', 0) == 0 and pr['skinned']]
prims = []
for k in lod0:
    pr = m.primitives[k]
    _, near = dtree.query(pr['positions'][:, :3] if pr['positions'].shape[1] > 3 else pr['positions'])
    prims.append((k, vp[near]))


def body_points(world, tier):
    P = m.skinned_positions(world)
    out = []
    for k, piece in prims:
        drop = np.isin(piece, list(REMOVE | (QUIVER if tier in 'bc' else set())))
        out.append(P[k][0][~drop])
    return np.vstack(out)


def to_bind(points, world, joint):
    j = on.index(joint)
    bind = np.linalg.inv(m.inverse_binds[list(m.joints).index(j)])
    M = bind @ np.linalg.inv(world[j])
    return (np.c_[points, np.ones(len(points))] @ M.T)[:, :3]


def shell(part):
    """The shell's inner and outer radius per direction from its centre (a 48 x 96 grid of rays cast once at bind
    pose against its triangles: nearest and farthest hit); directions the shell does not cover have no value."""
    z = np.load(HERE / 'work' / 'l6b' / 'parts' / f'{part}.npz')
    P, T = z['pos'].astype(float), z['tri'].astype(int)
    if part.startswith('helm'):
        ax = fit['axis']
        centre = np.array([ax[0], P[:, 1].min() + 0.03, ax[1]])
    elif 'axis_start' in fit[part]:
        return axis_shell(part, z, P, T)
    else:
        centre = np.array(fit[part]['centre'])
    th = np.linspace(0, np.pi, 48)
    ph = np.linspace(-np.pi, np.pi, 96, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    D = np.stack([np.sin(TH) * np.cos(PH), np.cos(TH), np.sin(TH) * np.sin(PH)], -1).reshape(-1, 3)
    v0, e1, e2 = P[T[:, 0]] - centre, P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    rin = np.full(len(D), np.nan)
    rout = np.full(len(D), np.nan)
    for i0 in range(0, len(D), 256):
        d = D[i0:i0 + 256][:, None, :]
        pv = np.cross(d, e2[None])
        det = np.einsum('ijk,jk->ij', pv, e1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        tv = -v0[None]
        u = np.einsum('ijk,ijk->ij', np.broadcast_to(tv, pv.shape), pv) * inv
        qv = np.cross(np.broadcast_to(tv, pv.shape), e1[None])
        v = np.einsum('ijk,ijk->ij', np.broadcast_to(d, qv.shape), qv) * inv
        t = np.einsum('ijk,jk->ij', qv, e2) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        tt = np.where(hit, t, np.nan)
        with np.errstate(all='ignore'):
            rin[i0:i0 + 256] = np.nanmin(tt, 1)
            rout[i0:i0 + 256] = np.nanmax(tt, 1)
    return str(z['joint']), centre, (th, ph), rin.reshape(TH.shape), rout.reshape(TH.shape)


def axis_frame(part):
    A0, D = np.array(fit[part]['axis_start']), np.array(fit[part]['axis_dir'])
    up = np.array([0.0, 1.0, 0.0])
    Nn = up - (up @ D) * D
    return A0, D, Nn / np.linalg.norm(Nn), np.array([0.0, 0.0, 1.0])


def axis_shell(part, z, P, T):
    """Inner and outer radius of a plate round its axis: rays from A0 + u D square to D at angle v (from up towards
    the front), nearest and farthest hit."""
    A0, D, Nn, F = axis_frame(part)
    us = np.linspace(-0.02, 0.30, 81)
    vs = np.radians(np.linspace(-120.0, 120.0, 121))
    U, V = np.meshgrid(us, vs, indexing='ij')
    O = (A0 + U[..., None] * D).reshape(-1, 3)
    Dr = (np.cos(V)[..., None] * Nn + np.sin(V)[..., None] * F).reshape(-1, 3)
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    rin = np.full(len(O), np.nan)
    rout = np.full(len(O), np.nan)
    for i0 in range(0, len(O), 128):
        d = Dr[i0:i0 + 128][:, None, :]
        tv = O[i0:i0 + 128][:, None, :] - P[T[:, 0]][None]
        pv = np.cross(d, e2[None])
        det = np.einsum('ijk,jk->ij', pv, e1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        u = np.einsum('ijk,ijk->ij', tv, pv) * inv
        qv = np.cross(tv, e1[None])
        v = np.einsum('ijk,ijk->ij', np.broadcast_to(d, qv.shape), qv) * inv
        t = np.einsum('ijk,jk->ij', qv, e2) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        tt = np.where(hit, t, np.nan)
        with np.errstate(all='ignore'):
            rin[i0:i0 + 128] = np.nanmin(tt, 1)
            rout[i0:i0 + 128] = np.nanmax(tt, 1)
    return str(z['joint']), ('axis', part), (us, vs), rin.reshape(U.shape), rout.reshape(U.shape)


def radial(Q, centre, grid, R):
    if isinstance(centre, tuple):
        A0, D, Nn, F = axis_frame(centre[1])
        us, vs = grid
        q = Q - A0
        u = q @ D
        rho = q - u[:, None] * D
        r = np.linalg.norm(rho, axis=1)
        v = np.arctan2(rho @ F, rho @ Nn)
        i = np.round((u - us[0]) / (us[1] - us[0])).astype(int)
        j = np.round((v - vs[0]) / (vs[1] - vs[0])).astype(int)
        inside = (i >= 0) & (i < len(us)) & (j >= 0) & (j < len(vs))
        out = np.full(len(Q), np.nan)
        out[inside] = R[i[inside], j[inside]]
        return r, out
    th, ph = grid
    v = Q - centre
    r = np.linalg.norm(v, axis=1)
    t = np.arccos(np.clip(v[:, 1] / np.maximum(r, 1e-9), -1, 1))
    p = np.arctan2(v[:, 2], v[:, 0])
    i = np.clip(np.round(t / np.pi * (len(th) - 1)).astype(int), 0, len(th) - 1)
    j = np.round((p + np.pi) / (2 * np.pi) * len(ph)).astype(int) % len(ph)
    return r, R[i, j]


def shield_test():
    src = (HERE / 'scripts' / 'xb_shield.py').read_text()
    vals = re.search(r'^W, TOP, BOT, RC, THK, Z0, LEAN, X0 = (.*)$', src, re.M).group(1)
    W, TOP, BOT, RC, THK, Z0, LEAN, X0 = (float(x) for x in vals.split(','))
    g = gp.Glb(HERE / 'export' / 'rob_crossbowman_shield_b.glb')
    pr = g.json['meshes'][0]['primitives'][0]
    V = np.asarray(g.accessor(pr['attributes']['POSITION']), float)
    j = on.index(SHIELD_JOINT)
    bind = np.linalg.inv(m.inverse_binds[list(m.joints).index(j)])
    Vb = (np.c_[V, np.ones(len(V))] @ bind.T)[:, :3]
    hull = Delaunay(Vb[:, :2])

    def depth(Q):
        inside = hull.find_simplex(Q[:, :2]) >= 0
        x, y = Q[:, 0] - X0, Q[:, 1]
        zin = Z0 + x ** 2 / (2 * RC) - (y - (TOP + BOT) / 2) * np.tan(np.radians(LEAN)) + THK / 2
        dep = np.where(inside, zin - Q[:, 2], -1.0)
        k = int(np.argmax(dep))
        return float(dep[k]), Q[k]
    return depth


report, worst = {}, 0.0
rest_world = m.world({})
for part in parts:
    tier = TIER[part]
    res = {}
    if part == 'shield_b':
        depth = shield_test()
        for clip in clips:
            ts = m.clip_times(clip)
            best = (-1.0, None, None)
            for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
                w = m.world(m.sample(clip, t))
                v, q = depth(to_bind(body_points(w, tier), w, SHIELD_JOINT))
                if v > best[0]:
                    best = (v, float(t), q)
            res[clip] = {'behind_cm': round(max(best[0], 0) * 100, 2), 't': best[1],
                         'at_bind_xyz': None if best[0] <= 0 else np.round(best[2], 3).tolist()}
    else:
        joint, centre, grid, rin, rout = shell(part)
        rest_pts = body_points(rest_world, tier)
        Q0 = to_bind(rest_pts, rest_world, joint)
        r0, ri = radial(Q0, centre, grid, rin)
        under = ~np.isnan(ri) & (r0 < ri) & (r0 > ri - 0.04)
        for clip in clips:
            ts = m.clip_times(clip)
            best = (-1.0, None)
            for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
                w = m.world(m.sample(clip, t))
                Q = to_bind(body_points(w, tier), w, joint)[under]
                r, ro = radial(Q, centre, grid, rout)
                s_ = np.where(np.isnan(ro), -1.0, r - ro)
                k = int(np.argmax(s_)) if len(s_) else 0
                v = float(s_[k]) if len(s_) else -1.0
                if v > best[0]:
                    best = (v, float(t), int(np.flatnonzero(under)[k]))
            res[clip] = {'poke_cm': round(max(best[0], 0) * 100, 2), 't': best[1]}
            if best[0] > 0:
                res[clip]['at_bind_xyz'] = np.round(rest_pts[best[2]], 3).tolist()
        res['under_vertices'] = int(under.sum())
    vals = [max(r.get('poke_cm', 0), r.get('behind_cm', 0)) for r in res.values() if isinstance(r, dict)]
    worst = max(worst, max(vals))
    report[part] = res
    print('PARTGATE', part, json.dumps(res))
json.dump(report, open(HERE / 'work' / 'l6b' / 'partgate.json', 'w'), indent=1)
print('PARTGATE', 'PASS' if worst <= LIMIT * 100 else 'FAIL', 'worst', round(worst, 2), 'cm')
