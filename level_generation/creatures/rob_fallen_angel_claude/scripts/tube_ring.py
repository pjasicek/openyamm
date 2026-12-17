"""Forearm fix v6 (rob_fix_fa, 2026-12-12): the base Angel's forearm is a separate vambrace tube (own mesh part from
just below the elbow to past the wrist; a pointed, flared top flange and a rolled wrist lip) laid over the upper arm's
end and the hand's base. tube_flush.py pressed the tube onto the arm, but its pointed rim outline still read as a
cuff. This one reshapes the rims:

- each open rim of the tube is straightened into a plain ring: per angle round the forearm axis, the tube's vertices
  between the rim and `span` (t, fraction elbow->wrist) inside it are slid along the axis so the rim lands on one
  ring t (`--ring-top`, `--ring-wrist`, per side) and the rows behind it are spaced evenly (the flange points and
  notches vanish; no vertex is added or removed, UVs and weights stay);
- every tube vertex is set on the inner surface under it (upper arm end, hand base; a ray from the axis) + a margin
  that ramps from `--rim-margin` cm at the ring to `--margin` cm `--margin-t` inside it, never further out than it
  was beyond the rim zone; vertices with nothing under them take their neighbours' shrink (gaussian in t and angle);
- near the rings the tube's normals blend into the inner surface's normals (barycentric at the ray hit), so the
  shading runs across the ring without a step;
- the inner parts' vertices hidden under the tube shrink by `--inner` (ramped in over `--inner-t0..t1` t from the
  ring), so they stay under the tube when the elbow bends;
- UVs, weights, indices and everything else byte for byte; positions and normals go into new accessors.
Usage: tube_ring.py <in glb> <out glb> --ring-top R,L --ring-wrist R,L [--side R,L] [--span 0.12] [--margin 0.2]
       [--rim-margin 0.05] [--margin-t 0.08] [--normal-t 0.06] [--inner 0.25] [--inner-t0 0.03] [--inner-t1 0.12]
       [--fade 0.08] [--under 0.15]"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402


def ray_hits(orig, dirs, V, T):
    """Per ray: (largest positive distance at which it hits a triangle of T or nan, that triangle's row, u, v)."""
    p0, p1, p2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    out = np.full(len(orig), np.nan)
    tri = np.full(len(orig), -1)
    uv = np.zeros((len(orig), 2))
    for i in range(len(orig)):
        o, d = orig[i], dirs[i]
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        good = np.abs(det) > 1e-14
        inv = np.where(good, 1.0 / np.where(good, det, 1.0), 0.0)
        s = o - p0
        u = (s * h).sum(1) * inv
        q = np.cross(s, e1)
        v = (q @ d) * inv
        t = (e2 * q).sum(1) * inv
        hit = good & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-6)
        if hit.any():
            k = np.nonzero(hit)[0][np.argmax(t[hit])]
            out[i], tri[i], uv[i] = t[k], k, (u[k], v[k])
    return out, tri, uv


def periodic_interp(theta, th_k, val_k):
    """Interpolate values given at angles th_k (radians) at angles theta, wrapping round the circle."""
    o = np.argsort(th_k)
    th, va = th_k[o], val_k[o]
    th = np.concatenate([th - 2 * np.pi, th, th + 2 * np.pi])
    va = np.concatenate([va, va, va])
    return np.interp(theta, th, va)


ap = argparse.ArgumentParser()
ap.add_argument('inp')
ap.add_argument('out')
ap.add_argument('--side', default='R,L')
ap.add_argument('--ring-top', required=True)
ap.add_argument('--ring-wrist', required=True)
ap.add_argument('--span', type=float, default=0.12)
ap.add_argument('--margin', type=float, default=0.2)
ap.add_argument('--rim-margin', type=float, default=0.05)
ap.add_argument('--margin-t', type=float, default=0.08)
ap.add_argument('--normal-t', type=float, default=0.06)
ap.add_argument('--inner', type=float, default=0.25)
ap.add_argument('--inner-t0', type=float, default=0.03)
ap.add_argument('--inner-t1', type=float, default=0.12)
ap.add_argument('--fade', type=float, default=0.08)
ap.add_argument('--under', type=float, default=0.15)
a = ap.parse_args()
G = Glb(a.inp)
doc = G.doc
names = [n.get('name', '') for n in doc['nodes']]
skin = doc['skins'][0]
jn = [names[j] for j in skin['joints']]
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
N = G.accessor(prim['attributes']['NORMAL']).astype(np.float64)
J = G.accessor(prim['attributes']['JOINTS_0'])
W = G.accessor(prim['attributes']['WEIGHTS_0'])
T = G.accessor(prim['indices']).reshape(-1, 3)
key = np.round(P / 1e-4).astype(np.int64)
_, first, weld = np.unique(key, axis=0, return_index=True, return_inverse=True)
weld = weld.ravel()
U = P[first]
TW = weld[T]
nv = len(U)
rows = np.concatenate([TW[:, 0], TW[:, 1], TW[:, 2]])
cols = np.concatenate([TW[:, 1], TW[:, 2], TW[:, 0]])
_, comp = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
tri_comp = comp[TW[:, 0]]
ecount = defaultdict(int)
for tri in TW:
    for i in range(3):
        u, v = tri[i], tri[(i + 1) % 3]
        ecount[(min(u, v), max(u, v))] += 1
# smooth normals of the original surface per welded vertex (for the inner surface's normal at a hit)
fn0 = np.cross(U[TW[:, 1]] - U[TW[:, 0]], U[TW[:, 2]] - U[TW[:, 0]])
acc0 = np.zeros((nv, 3))
for k in range(3):
    np.add.at(acc0, TW[:, k], fn0)
VN0 = acc0 / np.maximum(np.linalg.norm(acc0, axis=1, keepdims=True), 1e-12)
newU = U.copy()
moved = np.zeros(nv, bool)
nblend = {}                      # welded vertex -> (inner normal, weight)
sides = a.side.split(',')
for si, side in enumerate(sides):
    ring_top = float(a.ring_top.split(',')[si])
    ring_wr = float(a.ring_wrist.split(',')[si])
    fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
    hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
    e, w = bind[fa], bind[hand]
    L = np.linalg.norm(w - e)
    ax = (w - e) / L
    ref = np.cross(ax, [0.0, 0.0, 1.0])
    ref /= np.linalg.norm(ref)
    ref2 = np.cross(ax, ref)
    chain = [jn.index(n) for n in jn if side_of(n) == side and re.search(r'arm|hand|finger|thumb', n, re.I)]
    armw_v = (W * np.isin(J, chain)).sum(1)
    armw = np.zeros(nv)
    np.maximum.at(armw, weld, armw_v)
    d = U - e
    al = d @ ax
    t = al / L
    rv = d - np.outer(al, ax)
    r = np.linalg.norm(rv, axis=1)
    ang = np.arctan2(rv @ ref2, rv @ ref)
    near = (armw > 0.5) & (t > -0.2) & (t < 1.3) & (r < 0.10)
    tube, best = None, 0
    for c in np.unique(comp[near]):
        allc = comp == c
        here = allc & near
        if here.sum() / allc.sum() > 0.9 and t[here].min() < 0.15 and t[here].max() > 0.9 and here.sum() > best:
            tube, best = c, here.sum()
    assert tube is not None, ('no tube part', side)
    tv = np.nonzero(comp == tube)[0]
    inner_c = [c for c in np.unique(comp[near]) if c != tube]
    inner_t = np.nonzero(np.isin(tri_comp, inner_c))[0]
    tube_t = np.nonzero(tri_comp == tube)[0]
    ct = U[TW[inner_t]].mean(1) - e
    ctt = ct @ ax / L
    ctr = np.linalg.norm(ct - np.outer(ct @ ax, ax), axis=1)
    inner_t = inner_t[(ctt > -0.3) & (ctt < 1.4) & (ctr < 0.12)]
    edge = np.array(sorted({x for (u, v), c in ecount.items() if c == 1 and comp[u] == tube for x in (u, v)}))
    top_e, wr_e = edge[t[edge] < 0.5], edge[t[edge] >= 0.5]
    print(f'SIDE {side}: tube part {tube} ({len(tv)} verts), top rim t {t[top_e].min():+.3f}..{t[top_e].max():+.3f} '
          f'-> ring {ring_top:+.3f}; wrist rim t {t[wr_e].min():+.3f}..{t[wr_e].max():+.3f} -> ring {ring_wr:+.3f}')
    # 1. slide along the axis: rims onto the rings, the rows behind them spread evenly over `span`
    tt = t[tv].copy()
    te_top = periodic_interp(ang[tv], ang[top_e], t[top_e])
    hi = max(ring_top, t[top_e].max()) + a.span
    m = tt < hi
    s = np.clip((tt[m] - te_top[m]) / np.maximum(hi - te_top[m], 1e-6), 0, 1)
    tt[m] = ring_top + s * (hi - ring_top)
    te_wr = periodic_interp(ang[tv], ang[wr_e], t[wr_e])
    lo = min(ring_wr, t[wr_e].min()) - a.span
    m = t[tv] > lo
    s = np.clip((te_wr[m] - t[tv][m]) / np.maximum(te_wr[m] - lo, 1e-6), 0, 1)
    tt[m] = ring_wr - s * (ring_wr - lo)
    dirs = rv[tv] / np.maximum(r[tv], 1e-9)[:, None]
    foot = e + np.outer(tt * L, ax)
    # 2. radius: on the inner surface + a margin ramping from the rings
    r_in, hit_t, hit_uv = ray_hits(foot, dirs, U, TW[inner_t])
    dring = np.minimum(np.abs(tt - ring_top), np.abs(ring_wr - tt))
    rimzone = (tt < ring_top + a.span) | (tt > ring_wr - a.span)
    ok = np.isfinite(r_in) & (r_in < r[tv] + 0.03)
    marg = (a.rim_margin + (a.margin - a.rim_margin) * np.clip(dring / a.margin_t, 0, 1)) / 100
    target = np.where(ok, np.where(rimzone, r_in + marg, np.minimum(r[tv], r_in + marg)), np.nan)
    ratio = target / np.maximum(r[tv], 1e-9)
    free = ~ok
    if free.any():
        dt = (tt[free][:, None] - tt[ok][None, :]) / a.fade
        da = np.angle(np.exp(1j * (ang[tv][free][:, None] - ang[tv][ok][None, :]))) / np.radians(35)
        wgt = np.exp(-dt ** 2 - da ** 2)
        fill = (wgt * ratio[ok][None, :]).sum(1) / np.maximum(wgt.sum(1), 1e-12)
        cover = np.clip(wgt.sum(1), 0, 1)
        ratio[free] = np.minimum(1.0, fill * cover + (1 - cover))
    newU[tv] = foot + rv[tv] * ratio[:, None]
    moved[tv] = True
    print(f'  tube: {int(ok.sum())} verts on an inner surface, {int(free.sum())} free (rim zone '
          f'{int((free & rimzone).sum())}); slide max {np.abs(tt - t[tv]).max() * L * 100:.2f} cm, radius '
          f'{r[tv].min() * 100:.2f}..{r[tv].max() * 100:.2f} -> {(r[tv] * ratio).min() * 100:.2f}..'
          f'{(r[tv] * ratio).max() * 100:.2f} cm')
    fr = free & rimzone
    if fr.any():
        print(f'  free rim-zone verts: {int((fr & ~np.isfinite(r_in)).sum())} with no inner surface under them, '
              f'{int((fr & np.isfinite(r_in)).sum())} with it > 3 cm out; their t '
              f'{np.round(np.sort(tt[fr]), 3).tolist()}')
    # 3. normals near the rings: blend into the inner surface's normal at the hit
    for k in np.nonzero(ok & (dring < a.normal_t))[0]:
        tri = TW[inner_t[hit_t[k]]]
        u_, v_ = hit_uv[k]
        nin = VN0[tri[0]] * (1 - u_ - v_) + VN0[tri[1]] * u_ + VN0[tri[2]] * v_
        nblend[tv[k]] = (nin / max(np.linalg.norm(nin), 1e-12), 1 - dring[k] / a.normal_t)
    # 4. inner vertices hidden under the tube shrink, ramped in from the rings
    iv = np.nonzero(np.isin(comp, inner_c) & near)[0]
    iv = iv[(t[iv] > ring_top) & (t[iv] < ring_wr)]
    di = np.minimum(t[iv] - ring_top, ring_wr - t[iv])
    k_ = 1 - a.inner * np.clip((di - a.inner_t0) / (a.inner_t1 - a.inner_t0), 0, 1)
    # ... and never closer than `under` cm below the reshaped tube (a low-poly tube chord could leave an inner vertex
    # standing through it)
    ifoot = e + np.outer(al[iv], ax)
    idir = rv[iv] / np.maximum(r[iv], 1e-9)[:, None]
    r_tube, _, _ = ray_hits(ifoot, idir, newU, TW[tube_t])
    r_new = r[iv] * k_
    clamp = np.isfinite(r_tube) & (r_new > r_tube - a.under / 100)
    r_new = np.where(clamp, r_tube - a.under / 100, r_new)
    newU[iv] = ifoot + idir * r_new[:, None]
    moved[iv] |= r_new < r[iv] - 1e-6
    print(f'  inner verts clamped under the tube: {int(clamp.sum())}')
    print(f'  inner verts inside the rings: {len(iv)}, shrunk {int((k_ < 1).sum())}')
Pn = newU[weld]
fn = np.cross(Pn[T[:, 1]] - Pn[T[:, 0]], Pn[T[:, 2]] - Pn[T[:, 0]])
acc = np.zeros((nv, 3))
for k in range(3):
    np.add.at(acc, TW[:, k], fn)
nn = acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)
for vtx, (nin, wgt) in nblend.items():
    b = nn[vtx] * (1 - wgt) + nin * wgt
    nn[vtx] = b / max(np.linalg.norm(b), 1e-12)
mv = moved[weld]
Nn = np.where(mv[:, None], nn[weld], N)
print('MOVED welded verts', int(moved.sum()), 'split verts', int(mv.sum()), 'normals blended', len(nblend))
for sem, data in (('POSITION', Pn), ('NORMAL', Nn)):
    accd = dict(doc['accessors'][prim['attributes'][sem]])
    accd.pop('sparse', None)
    doc['accessors'].append(accd)
    prim['attributes'][sem] = len(doc['accessors']) - 1
    G.set_accessor(prim['attributes'][sem], data.astype(np.float32))
G.save(a.out)
print('RINGED', a.out)
