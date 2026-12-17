"""Forearm fix (rob_fix_fa, 2026-12-12): the base Angel's forearm is a separate vambrace tube (its own mesh part from
just below the elbow to past the wrist, a flared top rim with a pointed flange, a rolled lip at the wrist) laid over
the upper arm's end and the hand's base. This deflates the tube into a natural forearm on the variant body:

- the tube part per arm is found by connectivity (vertices welded by position; the part lying wholly on the arm and
  spanning the forearm); the parts inside it (upper arm end, hand) are the inner parts;
- every tube vertex where an inner surface lies under it (a ray from the forearm axis through the vertex hits an inner
  triangle) moves inward to that surface + `margin` cm (never outward): the flare, the flange and the wrist lip lie
  flush on the arm, so no ring or step remains;
- tube vertices with nothing under them (mid forearm) take the neighbours' shrink, fading with distance along the arm
  (gaussian, sigma `fade` in t and 35 deg round the axis), so the forearm keeps its own taper with no kink;
- the inner parts' covered vertices (hidden under the tube) shrink by `inner` (fraction) beyond `inner_t` (t) so the
  hidden upper arm end stays under the tube when the elbow bends (hidden geometry only);
- UVs, weights, indices and everything else byte for byte; normals of moved vertices recomputed (area-weighted over
  their welded copies' faces in the same part).
Usage: tube_flush.py <in glb> <out glb> [--side R,L] [--margin 0.2] [--fade 0.08] [--inner 0.0] [--inner-t 0.08]"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402


def ray_hits(orig, dirs, V, T):
    """Per ray (orig[i], dirs[i]) the largest positive distance at which it hits any triangle in T (nan if none)."""
    p0, p1, p2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    out = np.full(len(orig), np.nan)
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
            out[i] = t[hit].max()
    return out


ap = argparse.ArgumentParser()
ap.add_argument('inp')
ap.add_argument('out')
ap.add_argument('--side', default='R,L')
ap.add_argument('--margin', type=float, default=0.2)
ap.add_argument('--fade', type=float, default=0.08)
ap.add_argument('--inner', type=float, default=0.0)
ap.add_argument('--inner-t', type=float, default=0.0)
ap.add_argument('--edge-margin', type=float, default=0.08)
ap.add_argument('--edge-d0', type=float, default=1.0)
ap.add_argument('--edge-d1', type=float, default=3.0)
ap.add_argument('--cross-top', default=None)          # per side in --side order, comma separated
ap.add_argument('--cross-wrist', default='1.0')
ap.add_argument('--cross-w', type=float, default=0.04)
ap.add_argument('--sink', type=float, default=0.3)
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
U = P[first]                      # welded positions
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
newU = U.copy()
moved = np.zeros(nv, bool)
for side in a.side.split(','):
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
        frac = here.sum() / allc.sum()
        if frac > 0.9 and t[here].min() < 0.15 and t[here].max() > 0.9 and here.sum() > best:
            tube, best = c, here.sum()
    assert tube is not None, ('no tube part', side)
    tv = np.nonzero(comp == tube)[0]
    inner_c = [c for c in np.unique(comp[near]) if c != tube]
    inner_t = np.nonzero(np.isin(tri_comp, inner_c))[0]
    tube_t = np.nonzero(tri_comp == tube)[0]
    # keep only inner triangles near the forearm (speed)
    ct = U[TW[inner_t]].mean(1) - e
    ctt = ct @ ax / L
    ctr = np.linalg.norm(ct - np.outer(ct @ ax, ax), axis=1)
    inner_t = inner_t[(ctt > -0.3) & (ctt < 1.4) & (ctr < 0.12)]
    print(f'SIDE {side}: tube part {tube} ({len(tv)} welded verts, t {t[tv].min():+.2f}..{t[tv].max():+.2f}); '
          f'inner parts {inner_c} ({len(inner_t)} triangles near)')
    tube_edge = np.array(sorted({x for (u, v), c in ecount.items() if c == 1 and comp[u] == tube for x in (u, v)}))
    te_t = t[tube_edge]
    print(f'  tube edge: top t {te_t[te_t < 0.5].min():+.3f}..{te_t[te_t < 0.5].max():+.3f}, wrist t '
          f'{te_t[te_t >= 0.5].min():+.3f}..{te_t[te_t >= 0.5].max():+.3f}')
    for c in inner_c:
        m = (comp == c) & near
        print(f'  inner part {c}: {m.sum()} verts near, t {t[m].min():+.3f}..{t[m].max():+.3f}, '
              f'r {r[m].min() * 100:.2f}..{r[m].max() * 100:.2f} cm')
    # crossing rings (--cross-top/--cross-wrist): beyond them the tube goes under the upper arm / the hand, so the
    # tube's open rims (pointed flange, wrist lip) are hidden and the parts meet along a plain ring instead
    cross = a.cross_top is not None
    if cross:
        si = a.side.split(',').index(side)
        c_top = float(a.cross_top.split(',')[si])
        c_wr = float(a.cross_wrist.split(',')[si])

        def cross_w(tt):
            """1 where the tube lies over the inner part, 0 where it goes under it (smooth over +-cross_w)."""
            up = np.clip((tt - c_top + a.cross_w) / (2 * a.cross_w), 0, 1)
            dn = np.clip((c_wr + a.cross_w - tt) / (2 * a.cross_w), 0, 1)
            return np.minimum(up, dn) ** 2 * (3 - 2 * np.minimum(up, dn))
    # 1. inner covered vertices shrink (hidden under the tube)
    if a.inner > 0:
        iv = np.nonzero(np.isin(comp, inner_c))[0]
        iv = iv[near[iv] & (t[iv] >= a.inner_t * 0.5)]
        foot = e + np.outer(al[iv], ax)
        dirs = rv[iv] / np.maximum(r[iv], 1e-9)[:, None]
        hit = ray_hits(foot, dirs, U, TW[tube_t])
        cov = np.isfinite(hit) & (hit > r[iv] - 1e-4)
        # the shrink ramps in with the distance from the tube's open edge (edge_d0 -> edge_d1 cm): the arm surface
        # seen through the edge's notches stays where it was, so no gap opens there
        if cross:
            # inner parts stay whole where they lie over the tube; shrink only well inside the crossing rings
            ramp = np.clip((cross_w(t[iv]) - 0.5) * 2, 0, 1)
        else:
            de, _ = cKDTree(U[tube_edge]).query(U[iv])
            ramp = np.clip((de * 100 - a.edge_d0) / (a.edge_d1 - a.edge_d0), 0, 1)
        k = 1 - a.inner * ramp
        sel = iv[cov]
        newU[sel] = foot[cov] + rv[sel] * k[cov][:, None]
        moved[sel] = True
        print(f'  inner covered verts shrunk: {len(sel)} (factor down to {1 - a.inner:.2f})')
    # 2. tube vertices onto the inner surface + margin
    foot = e + np.outer(al[tv], ax)
    dirs = rv[tv] / np.maximum(r[tv], 1e-9)[:, None]
    Vin = U          # the original inner surface: the tube edge stays over it
    r_in = ray_hits(foot, dirs, Vin, TW[inner_t])
    r_in = np.where(np.isfinite(r_in) & (r_in < r[tv] + 0.02), r_in, np.nan)
    flush = np.isfinite(r_in)
    margin = np.where(np.isin(tv, tube_edge), a.edge_margin, a.margin) / 100
    target = np.where(flush, np.minimum(r[tv], r_in + margin), r[tv])
    shrink = 1 - target / np.maximum(r[tv], 1e-9)        # 0 = unchanged
    # 3. free tube vertices: neighbours' shrink, faded
    free = ~flush
    if free.any() and flush.any():
        dt = (t[tv][free][:, None] - t[tv][flush][None, :]) / a.fade
        da = np.angle(np.exp(1j * (ang[tv][free][:, None] - ang[tv][flush][None, :]))) / np.radians(35)
        wgt = np.exp(-dt ** 2 - da ** 2)
        s = (wgt * shrink[flush][None, :]).sum(1) / np.maximum(wgt.sum(1), 1e-12)
        shrink[free] = s * np.clip(wgt.sum(1), 0, 1)
    if cross:
        # flush vertices beyond the crossing rings sink under the inner surface by `sink` cm
        cw = cross_w(t[tv])
        under = np.where(flush, r_in - a.sink / 100, r[tv])
        tgt = np.where(flush, cw * (r[tv] * (1 - shrink)) + (1 - cw) * under, r[tv] * (1 - shrink))
        shrink = 1 - tgt / np.maximum(r[tv], 1e-9)
        print(f'  crossing: {int((flush & (cw < 0.5)).sum())} tube verts under the inner parts, '
              f'{int((~flush & (cw < 0.5)).sum())} beyond the rings with nothing under them')
    newU[tv] = foot + rv[tv] * (1 - shrink)[:, None]
    moved[tv] |= shrink > 1e-5
    print(f'  tube: {int(flush.sum())} verts over an inner surface, {int(free.sum())} free; shrink max '
          f'{shrink.max() * 100:.1f} %, inward max {np.max(r[tv] * shrink) * 100:.2f} cm')
    for s0 in np.arange(-0.05, 1.25, 0.1):
        m = (t[tv] >= s0) & (t[tv] < s0 + 0.1)
        if m.any():
            rr = r[tv][m] * 100
            rn = rr * (1 - shrink[m])
            print(f'    t {s0:+.2f} n {m.sum():3d} r max {rr.max():5.2f} -> {rn.max():5.2f}  med {np.median(rr):5.2f} '
                  f'-> {np.median(rn):5.2f}')
# write positions and normals of moved vertices
Pn = newU[weld]
fn = np.cross(Pn[T[:, 1]] - Pn[T[:, 0]], Pn[T[:, 2]] - Pn[T[:, 0]])      # area-weighted
acc = np.zeros((nv, 3))
for k in range(3):
    np.add.at(acc, TW[:, k], fn)
mv = moved[weld]
nn = acc[weld]
nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
Nn = np.where(mv[:, None], nn, N)
print('MOVED welded verts', int(moved.sum()), 'split verts', int(mv.sum()))
for sem, data in (('POSITION', Pn), ('NORMAL', Nn)):
    accd = dict(doc['accessors'][prim['attributes'][sem]])
    accd.pop('sparse', None)
    doc['accessors'].append(accd)
    prim['attributes'][sem] = len(doc['accessors']) - 1
    G.set_accessor(prim['attributes'][sem], data.astype(np.float32))
G.save(a.out)
print('FLUSHED', a.out)
