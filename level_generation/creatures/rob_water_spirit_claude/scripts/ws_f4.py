"""Audit fix F4 (2026-12-12, 0 credits): the base gorgon's leftovers off one tier's UV'd LOD0, before the splice.
Close-up audit rows 1-3, 6, 7, 9 (`rise_of_baa/audit_20261212/water_spirit/REVIEW.md`):

- rods behind the elbows, the two snake heads on the breasts and the neck collar (separate parts: ForeArm, Spine2 and
  Neck parts) are deleted; the paint they left on the skin under them is clone-filled (claude_shared/clone_fill.py:
  each patch takes the texels a fixed UV shift away in the same chart);
- the flared wrist cuffs (the bracelets, the wrist end of each hand part) are pulled in onto the forearm: a cuff
  vertex's distance from the forearm axis becomes the forearm's own (ray cast to the arm in its direction) plus 1.5 mm,
  blended back to its own distance over the hand's first 3.5 cm;
- the crack round the scalp where the snake hair was cut (one open loop, a thin seam with triangular gaps) is closed
  by an ear fill (shortest new edge first); each fill triangle gets its own small chart in free atlas space, painted
  from the nearest kept surface (the seam's two sides);
- the tail's rattle stub (the flange and the open, turned-in tube end: the body's edge rings 0-3 from the tail's open
  end) is cut, and the tail closes with a tapered end (a quarter ellipse, 1.2 tail radii long), with its own chart
  painted by unrolling: a point at arc length s from the rim shows the tail surface s behind the rim at the same angle;
  the fluke plate moves along its normal so its plane runs through the taper's axis (it grows out of the tip instead
  of standing beside the stump);
- tier C: the fluke plate (a quadrilateral board) is re-cut with a forked outline: a V notch into the trailing edge
  (FORK depth of the plate's length), two lobes; UVs interpolated from the old plate's faces, so its paint stays.

Usage: ws_f4.py <skinned glb> <tier> <maps prefix> <out glb> <out maps prefix> [report json]"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
from glb import Glb, png  # noqa: E402
import clone_fill as cf  # noqa: E402
from gutter_fill import coverage  # noqa: E402
from hole_cap import bilinear  # noqa: E402

CUT_RING = 4          # tail: edge rings 0..CUT_RING-1 from the open end go
TAPER = 1.2           # tail end length in tail radii
TAPER_RINGS = 5
CUFF_GAP = 0.0015     # cuff over the forearm (m) where the forearm has ended inside the hand
CUFF_TUCK = 0.0015    # ... and under the forearm's surface where it has not: the rim's step goes inside the arm
CUFF_BLEND = 0.04     # m along the hand from the cuff's rim
FORK = 0.42           # C: notch depth, share of the plate length
FORK_OPEN = 0.30      # C: notch half-width at the trailing edge, share of the plate height
REACH = {'rod': 0.012, 'snake': 0.015, 'collar': 0.03}
MAPS = ('basecolor', 'metal_rough', 'normal')
NORMAL_KEEP = 0.5     # normal-map detail copied onto new charts at half strength


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def welded(P):
    _, w = np.unique(np.round(P / 1e-5).astype(np.int64), axis=0, return_inverse=True)
    return w.reshape(-1)


def components(w, T):
    n = w.max() + 1
    a = np.r_[w[T[:, 0]], w[T[:, 1]], w[T[:, 2]]]
    b = np.r_[w[T[:, 1]], w[T[:, 2]], w[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[w[T[:, 0]]]


def boundary_loops(w, T):
    """Open loops of triangles T (welded ids), each in the triangles' own direction (a -> b is an edge of a triangle
    of T), with one actual vertex id per welded id."""
    F = w[T]
    de = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]
    act = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
    und = np.sort(de, axis=1)
    u, inv, cnt = np.unique(und, axis=0, return_inverse=True, return_counts=True)
    bmask = cnt[inv.reshape(-1)] % 2 == 1      # an edge of three triangles (a flap left by the cut) counts too
    adj, actual, dirs = {}, {}, set()
    for (a, b), (va, vb) in zip(de[bmask], act[bmask]):
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
        dirs.add((a, b))
        actual.setdefault(a, va)
        actual.setdefault(b, vb)
    # closed walks over the boundary edges, undirected (the cut left some faces wound the other way), split at a
    # repeated vertex into simple loops; each loop then runs the way most of its edges run in their triangles
    loops = []
    for s in list(adj):
        while adj.get(s):
            walk, prev, v = [s], s, adj[s].pop()
            adj[v].remove(s)
            while v != s and adj.get(v):
                walk.append(v)
                nxt = adj[v].pop()
                adj[nxt].remove(v)
                v = nxt
            if v != s:
                continue
            stack = [walk]
            while stack:
                lp = stack.pop()
                pos = {}
                for i, x in enumerate(lp):
                    if x in pos:
                        j = pos[x]
                        stack += [lp[j:i], lp[:j] + lp[i:]]
                        break
                    pos[x] = i
                else:
                    if len(lp) >= 3:
                        fw = sum((lp[i], lp[(i + 1) % len(lp)]) in dirs for i in range(len(lp)))
                        loops.append(lp if 2 * fw >= len(lp) else lp[::-1])
    return loops, actual


def samples(P, T, step):
    """Points on triangles T about `step` apart, with their triangle and barycentric weights."""
    out_t, out_b = [], []
    rng = np.random.default_rng(3)
    for t in range(len(T)):
        a, b, c = P[T[t]]
        ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a))
        k = max(3, int(ar / step ** 2 * 2))
        u = rng.random((k, 2))
        f = u.sum(1) > 1
        u[f] = 1 - u[f]
        out_b.append(np.c_[1 - u.sum(1), u])
        out_t.append(np.full(k, t))
    return np.concatenate(out_t), np.vstack(out_b)


def ray_hits(o, d, tri):
    """Distances along ray o + s d to the triangles tri (M x 3 x 3); nan where missed."""
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - tri[:, 0]
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * d).sum(1) * inv
    t = (e2 * q).sum(1) * inv
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
    return np.where(hit, t, np.nan)


class Tier:
    def __init__(self, path):
        self.g = Glb(path)
        doc = self.g.doc
        self.prim = doc['meshes'][0]['primitives'][0]
        a = self.prim['attributes']
        self.P = self.g.accessor(a['POSITION']).astype(np.float64)
        self.N = self.g.accessor(a['NORMAL']).astype(np.float64)
        self.UV = self.g.accessor(a['TEXCOORD_0']).astype(np.float64)
        self.J = self.g.accessor(a['JOINTS_0'])
        self.W = self.g.accessor(a['WEIGHTS_0'])
        self.T = self.g.accessor(self.prim['indices']).reshape(-1, 3).astype(np.int64)
        names = [n.get('name', '') for n in doc['nodes']]
        skin = doc['skins'][0]
        self.jn = [names[j] for j in skin['joints']]
        ibm = self.g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4)
        self.jp = {n: np.linalg.inv(ibm[k].T)[:3, 3] for k, n in enumerate(self.jn)}
        self.dom = np.array([self.jn[j] for j in self.J[np.arange(len(self.J)), self.W.argmax(1)]])

    def add_verts(self, src, pos, nrm, uv):
        """New vertices copying skin from vertex ids src; returns their ids."""
        base = len(self.P)
        self.P = np.vstack([self.P, pos])
        self.N = np.vstack([self.N, unit(np.asarray(nrm, float))])
        self.UV = np.vstack([self.UV, uv])
        self.J = np.vstack([self.J, self.J[src]])
        self.W = np.vstack([self.W, self.W[src]])
        self.dom = np.r_[self.dom, self.dom[src]]
        return np.arange(base, base + len(pos))


def classify(tier, tl, main):
    parts = {}
    for c in np.unique(tl):
        if c == main:
            continue
        vs = np.unique(tier.T[tl == c])
        top = Counter(tier.dom[vs]).most_common(1)[0][0]
        n = int((tl == c).sum())
        kind = None
        if top.startswith('ForeArm_') and n < 200:
            kind = 'rod'
        elif top == 'Spine2' and n < 300:
            kind = 'snake'
        elif top == 'Neck' and n < 300:
            kind = 'collar'
        elif top == 'Tail_27':
            kind = 'plate'
        elif top in ('Hand_L', 'Hand_R') or (top.startswith(('ForeArmTwist', 'Thumb', 'Index', 'Middle', 'Ring',
                                                              'Pinky')) and n > 300):
            kind = 'hand_' + top[-1]
        parts.setdefault(kind, []).append(c)
    return parts


def cuffs(tier, tl, parts, main, rep):
    """Pulls each hand part's wrist cuff onto the forearm."""
    body_t = tier.T[tl == main]
    for side in 'LR':
        c = parts[f'hand_{side}'][0]
        p0, p1 = tier.jp[f'ForeArmTwist_{side}'], tier.jp[f'Hand_{side}']
        ax = unit(p1 - p0)
        vs = np.unique(tier.T[tl == c])
        t = (tier.P[vs] - p1) @ ax
        rim = t.min()
        arm = (np.char.startswith(tier.dom[body_t].astype(str), 'ForeArm')
           | np.char.startswith(tier.dom[body_t].astype(str), 'Hand')).all(1)
        near = body_t[arm & (np.linalg.norm(tier.P[body_t].mean(1) - p1, axis=1) < 0.16)]
        tri = tier.P[near]
        # the arm's own end inside the cuff: rays are cast where the arm is whole
        arm_end = ((tier.P[np.unique(near)] - p1) @ ax).max()
        t_end = rim + CUFF_BLEND
        ht = tier.T[tl == c]
        hc = (tier.P[ht].mean(1) - p1) @ ax
        end_tri = tier.P[ht[np.abs(hc - t_end) < 0.012]]
        moved, worst = 0, 0.0
        for k, v in enumerate(vs):
            if not tier.dom[v].startswith(('ForeArmTwist', 'Hand')):
                continue          # fingers and the thumb stay
            g = (t[k] - rim) / CUFF_BLEND
            if g >= 1:
                continue
            g = max(g, 0.0)
            keep = g * g * (3 - 2 * g)
            p = tier.P[v]
            foot = p1 + t[k] * ax
            rad = p - foot
            r_own = np.linalg.norm(rad)
            if r_own < 1e-6:
                continue
            d = rad / r_own
            o = p1 + min(t[k], arm_end - 0.012) * ax
            hits = ray_hits(o, d, tri)
            hits = hits[~np.isnan(hits) & (hits < 0.09)]
            if not len(hits):
                continue
            r_arm = hits.max()
            he = ray_hits(p1 + t_end * ax, d, end_tri)
            he = he[~np.isnan(he) & (he < 0.09)]
            r_end = he.max() if len(he) else r_own
            gap = -CUFF_TUCK if t[k] < arm_end - 0.004 else CUFF_GAP
            r_new = (r_arm + gap) * (1 - keep) + min(r_end, r_own) * keep
            if r_new < r_own:
                tier.P[v] = foot + d * r_new
                moved += 1
                worst = max(worst, r_own - r_new)
        rep[f'cuff_{side}'] = {'moved': moved, 'most_in_mm': round(worst * 1000, 1), 'arm_end_t': round(arm_end, 3),
                               'rim_t': round(float(rim), 3)}


def ear_fill(P, loop, nrm_ref):
    """Triangles closing a loop (welded positions P, loop in the kept faces' direction): the triangulation of least
    total perimeter (dynamic programme over the polygon), triangles turned against the surface normals round them
    penalised, so no long chord crosses the opening."""
    L = list(loop)
    n = len(L)
    X = P[L]
    D = np.linalg.norm(X[:, None] - X[None], axis=2)
    NR = nrm_ref[L]
    cost = np.zeros((n, n))
    pick = np.full((n, n), -1)
    for gap in range(2, n):
        for i in range(n - gap):
            j = i + gap
            best, bk = np.inf, -1
            for k in range(i + 1, j):
                # triangle (L[k], L[i], L[j]) wound against the kept surface
                nt = np.cross(X[i] - X[k], X[j] - X[k])
                ln = np.linalg.norm(nt)
                pen = 0.0
                if ln > 1e-12 and (nt / ln) @ (NR[i] + NR[j] + NR[k]) < 0:
                    pen = 1.0
                c = cost[i, k] + cost[k, j] + D[i, k] + D[k, j] + D[i, j] + pen
                if c < best:
                    best, bk = c, k
            cost[i, j], pick[i, j] = best, bk
    tris, stack = [], [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j - i < 2:
            continue
        k = pick[i, j]
        tris.append((L[k], L[i], L[j]))
        stack += [(i, k), (k, j)]
    return tris


def tri_charts(tier, tris3d, dens, busy, margin=3):
    """Each triangle (3 x 3 positions) its own chart: laid flat, `dens` UV per metre, placed in free texels of
    `busy` (H x W, edited). Returns UVs (k x 3 x 2)."""
    H, W = busy.shape
    out = []
    for a, b, c in tris3d:
        e = b - a
        le = max(np.linalg.norm(e), 1e-6)
        x = e / le
        cc = c - a
        cx = cc @ x
        cy = np.linalg.norm(cc - cx * x)
        q = np.array([[0, 0], [le, 0], [cx, cy]]) * dens * W
        q -= q.min(0)
        w_, h_ = int(np.ceil(q[:, 0].max())) + 1, int(np.ceil(q[:, 1].max())) + 1
        free = ~busy
        fit = ndimage.minimum_filter(free.astype(np.uint8), size=(h_ + 2 * margin, w_ + 2 * margin), mode='constant')
        cand = np.argwhere(fit > 0)
        if not len(cand):
            raise SystemExit(f'no free atlas space for a fill triangle {w_} x {h_} px (edges m {np.linalg.norm(b - a):.3f} {np.linalg.norm(c - b):.3f} {np.linalg.norm(a - c):.3f}), free texels {int(free.sum())}')
        cy0, cx0 = cand[0]
        y0, x0 = cy0 - (h_ + 2 * margin) // 2 + margin, cx0 - (w_ + 2 * margin) // 2 + margin
        busy[max(y0 - margin, 0):y0 + h_ + margin, max(x0 - margin, 0):x0 + w_ + margin] = True
        uvp = (q + [x0 + 0.5, y0 + 0.5]) / [W, H]
        out.append(uvp)
    return np.array(out)


def raster_points(P3, UV3, H, W):
    """Per texel of triangles (k x 3 x 3 positions, k x 3 x 2 UVs): triangle id and 3D point."""
    k = len(P3)
    T = np.arange(3 * k).reshape(k, 3)
    return cf.raster(P3.reshape(-1, 3), UV3.reshape(-1, 2), T, H, W)


def finish_chart(img, chart_mask, margin=2):
    """Margin texels round a chart take the nearest chart texel."""
    ring = ndimage.binary_dilation(chart_mask, iterations=margin) & ~chart_mask
    if not ring.any():
        return
    _, (iy, ix) = ndimage.distance_transform_edt(~chart_mask, return_indices=True)
    img[ring] = img[iy[ring], ix[ring]]


def paint_by_lookup(maps, P3, UV3, lookup):
    """Paints each map's texels of the new triangles: lookup(points N x 3) -> source UVs N x 2."""
    for name, img in maps.items():
        H, W = img.shape[:2]
        tid, pts = raster_points(P3, UV3, H, W)
        sel = tid >= 0
        if not sel.any():
            continue
        src = lookup(pts[sel].astype(np.float64))
        val = bilinear(img, src)[:, :img.shape[2]]
        if name == 'normal':
            val = 128 + (val - 128) * NORMAL_KEEP
            val[:, 2] = np.maximum(val[:, 2], 128)
        img[sel] = np.clip(np.rint(val), 0, 255).astype(np.uint8)
        finish_chart(img, sel)


def surface_lookup(P, UV, T, step=0.002):
    """Nearest point of triangles T (by dense samples) -> its UV."""
    ti, bw = samples(P, T, step)
    pts = np.einsum('kj,kjd->kd', bw, P[T[ti]])
    uvs = np.einsum('kj,kjd->kd', bw, UV[T[ti]])
    tree = cKDTree(pts)

    def look(q):
        _, i = tree.query(q)
        return uvs[i]
    return look


def density(P, UV, T):
    t3, tu = P[T], UV[T]
    a3 = 0.5 * np.linalg.norm(np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]), axis=1)
    d1, d2 = tu[:, 1] - tu[:, 0], tu[:, 2] - tu[:, 0]
    au = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    ok = a3 > 1e-10
    return float(np.median(np.sqrt(au[ok] / a3[ok])))


def poly_tri(poly):
    """Ear clipping of a simple 2D polygon (counter-clockwise); index triples."""
    idx = list(range(len(poly)))
    out = []

    def area(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        n = len(idx)
        for k in range(n):
            a, b, c = idx[k - 1], idx[k], idx[(k + 1) % n]
            if area(poly[a], poly[b], poly[c]) <= 1e-12:
                continue
            if any(area(poly[a], poly[b], poly[p]) >= 0 and area(poly[b], poly[c], poly[p]) >= 0
                   and area(poly[c], poly[a], poly[p]) >= 0 for p in idx if p not in (a, b, c)):
                continue
            out.append((a, b, c))
            idx.pop(k)
            break
    out.append(tuple(idx))
    return out


def fork_plate(tier, tri_ids, rep):
    """C's forked fluke: a V notch cut into the plate's trailing edge. Every plate triangle the notch touches is
    clipped in the plate's plane (u along the plate from the root, v across) to the two pieces beside the notch; the
    pieces keep the original surface (positions, normals and UVs interpolated in each triangle, skin of its nearest
    corner), and a wall closes the cut between the front and back faces. Returns the plate's new triangles."""
    T = tier.T[tri_ids]
    vs = np.unique(T)
    P = tier.P
    cen = P[vs].mean(0)
    _, _, vt = np.linalg.svd(P[vs] - cen)
    nrm = vt[2]
    root = tier.jp['Tail_27']
    ax = root - tier.jp['Tail_26']                        # the tail's last bone, toward the plate
    d = unit(ax - (ax @ nrm) * nrm)
    up = np.cross(nrm, d)
    if up[1] < 0:
        up, nrm = -up, -nrm
    to2 = lambda X: np.c_[(X - cen) @ d, (X - cen) @ up]  # noqa: E731
    q = to2(P[vs])
    umin, umax = q[:, 0].min(), q[:, 0].max()
    tail_pts = q[q[:, 0] > umax - 0.25 * (umax - umin)]
    vmid = 0.5 * (tail_pts[:, 1].min() + tail_pts[:, 1].max())
    height = tail_pts[:, 1].max() - tail_pts[:, 1].min()
    apex = umax - FORK * (umax - umin)
    slope = FORK_OPEN * height / (umax - apex)
    # half-planes f(p) = a . (u, v) + c >= 0
    upper_line = (np.array([-slope, 1.0]), -vmid + slope * apex)      # above the notch's upper side
    lower_line = (np.array([-slope, -1.0]), vmid + slope * apex)      # below its lower side
    pieces = [[(np.array([0.0, 1.0]), -vmid), upper_line], [(np.array([0.0, -1.0]), vmid), lower_line]]
    wedge = [(-upper_line[0], -upper_line[1]), (-lower_line[0], -lower_line[1])]

    def clip(poly, planes, q3):
        """Sutherland-Hodgman on barycentric polygons."""
        for a, c in planes:
            if not poly:
                break
            f = [float(a @ (b @ q3) + c) for b in poly]
            out = []
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                if f[i] >= 0:
                    out.append(poly[i])
                if (f[i] >= 0) != (f[j] >= 0):
                    t = f[i] / (f[i] - f[j])
                    out.append(poly[i] + t * (poly[j] - poly[i]))
            poly = out
        return poly

    def area2(poly, q3):
        x = np.array([b @ q3 for b in poly])
        return 0.5 * abs(np.sum(x[:, 0] * np.roll(x[:, 1], -1) - np.roll(x[:, 0], -1) * x[:, 1]))

    fn = unit(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
    out_t, cut = [], {0: [], 1: []}
    eye = np.eye(3)
    n_clipped = 0
    for k, tri in enumerate(T):
        q3 = to2(P[tri])
        w = clip([eye[0], eye[1], eye[2]], wedge, q3)
        if len(w) < 3 or area2(w, q3) < 1e-9:
            out_t.append(tuple(tri))
            continue
        n_clipped += 1
        side = fn[k] @ nrm
        for pi, planes in enumerate(pieces):
            poly = clip([eye[0], eye[1], eye[2]], planes, q3)
            if len(poly) < 3 or area2(poly, q3) < 1e-10:
                continue
            ids = []
            for b in poly:
                m = int(np.argmax(b))
                if b[m] > 1 - 1e-9:
                    ids.append(int(tri[m]))
                else:
                    ids.append(int(tier.add_verts(np.array([tri[m]]), (b @ P[tri])[None], (b @ tier.N[tri])[None],
                                                  (b @ tier.UV[tri])[None])[0]))
            for i in range(1, len(ids) - 1):
                out_t.append((ids[0], ids[i], ids[i + 1]))
            # cut edges: on this piece's notch side
            a, c = planes[1]
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                fi, fj = a @ (poly[i] @ q3) + c, a @ (poly[j] @ q3) + c
                if abs(fi) < 1e-7 and abs(fj) < 1e-7 and abs(side) > 0.5:
                    cut[pi].append((ids[i], ids[j], side > 0))
    # walls: between the front and the back cut polylines of each notch side, sampled at every cut vertex's u
    n_wall = 0
    P = tier.P                     # the clipped pieces' vertices included
    for pi, segs in cut.items():
        a = pieces[pi][1][0]
        wall_n = unit(-(a[0] * d + a[1] * up))
        poly = {True: [], False: []}
        for i, j, front in segs:
            ui, uj = (P[i] - cen) @ d, (P[j] - cen) @ d
            if ui > uj:
                i, j, ui, uj = j, i, uj, ui
            if uj - ui > 1e-7:
                poly[front].append((ui, uj, i, j))
        if not poly[True] or not poly[False]:
            continue

        def at(segs_, u):
            for u0, u1, i, j in segs_:
                if u0 - 1e-7 <= u <= u1 + 1e-7:
                    t = (u - u0) / (u1 - u0)
                    return P[i] + t * (P[j] - P[i]), tier.UV[i] + t * (tier.UV[j] - tier.UV[i]), i
            return None
        lo = max(min(s[0] for s in poly[True]), min(s[0] for s in poly[False]))
        hi = min(max(s[1] for s in poly[True]), max(s[1] for s in poly[False]))
        us = sorted({u for s in poly[True] + poly[False] for u in s[:2] if lo - 1e-7 <= u <= hi + 1e-7})
        rows = []
        for u in us:
            f, b = at(poly[True], u), at(poly[False], u)
            if f is None or b is None:
                rows.append(None)
                continue
            ids = tier.add_verts(np.array([f[2], b[2]]), np.array([f[0], b[0]]), np.tile(wall_n, (2, 1)),
                                 np.array([f[1], f[1]]))
            rows.append(ids)
        for r0, r1 in zip(rows[:-1], rows[1:]):
            if r0 is None or r1 is None:
                continue
            for tri in ((r0[0], r0[1], r1[0]), (r1[0], r0[1], r1[1])):
                nn = np.cross(tier.P[tri[1]] - tier.P[tri[0]], tier.P[tri[2]] - tier.P[tri[0]])
                out_t.append(tri if nn @ wall_n >= 0 else (tri[0], tri[2], tri[1]))
                n_wall += 1
    rep['fork'] = {'clipped_triangles': n_clipped, 'triangles': len(out_t), 'old_triangles': int(len(T)),
                   'wall_triangles': n_wall, 'length_m': round(float(umax - umin), 3),
                   'notch_depth_m': round(float(umax - apex), 3), 'notch_width_m': round(float(2 * FORK_OPEN * height), 3)}
    return out_t


def paint_sash(img):
    """F5, Sea Witch. Follow the V already painted into the locked C atlas. The sash runs across
    the hips along atlas Y. Locate both hems in each row, then drape the pleats between them."""
    assert img.shape == (2048, 2048, 3)
    patch = img[845:1135, 976:1175]
    light = patch.min(axis=2) > 168
    labels, _ = ndimage.label(light)
    seam = labels[155, 145]
    assert seam and (labels == seam).sum() > 20000
    sash = labels == seam
    y, x = np.indices(sash.shape)
    width = np.where(sash, x, 0).max(axis=1) - np.where(sash, x, 199).min(axis=1)
    body = np.flatnonzero(width > 46)
    rows = np.arange(len(width))
    first = np.interp(rows, body, np.where(sash, x, 199).min(axis=1)[body])
    last = np.interp(rows, body, np.where(sash, x, 0).max(axis=1)[body])
    top = ndimage.gaussian_filter1d(first, 3)[:, None]
    bottom = ndimage.gaussian_filter1d(last, 3)[:, None]
    across = (y - 153) / 140
    v = np.clip((x - top) / (bottom - top), 0, 1)
    # Alternate slightly different arcs to gather the fabric at the hip knots.
    phase = (v + .048 * np.sin(v * 5 + across * 2.2) + .11 * (1 - across**2)) * (2 * np.pi * 3.2)
    folds = 177 + 32 * np.cos(phase) - 17 * np.cos(2 * phase + 1.5)
    cloth = folds + 4 * np.sin(2.4 * x + 1.25 * y) + 2 * np.sin(2.8 * y) - 28 * across**2
    silk = cloth[:, :, None] * [1.01, 1.0, 1.025]
    edge = np.minimum(v, 1 - v)
    gold = np.clip(1.7 - abs(edge - .057) / .025, 0, 1)[:, :, None]
    piping = (np.array([184, 142, 71]) + 31 * np.cos((edge - .048)[:, :, None] * 85))
    pigment = silk + gold * (piping - silk)
    # The loose ends are narrow and overlap the scale pattern. Fade out at the gathers.
    strength = np.minimum(1, np.minimum(y, len(width) - 1 - y) / 20) * sash
    patch[:] = np.clip(patch + strength[:, :, None] * (pigment - patch), 0, 255).round()
    return int(np.count_nonzero(strength))


def main():
    src, tier_id, maps_in, out_glb, maps_out = sys.argv[1:6]
    rep_path = sys.argv[6] if len(sys.argv) > 6 else None
    tier = Tier(src)
    rep = {'tier': tier_id, 'source': src}
    maps = {k: np.asarray(Image.open(f'{maps_in}_{k}.png').convert('RGB')).copy() for k in MAPS}
    w = welded(tier.P)
    tl = components(w, tier.T)
    main_c = int(np.argmax(np.bincount(tl)))
    parts = classify(tier, tl, main_c)
    rep['parts'] = {k: [int((tl == c).sum()) for c in v] for k, v in parts.items() if k}
    assert len(parts.get('rod', [])) == 2 and len(parts.get('snake', [])) == 2 and len(parts.get('collar', [])) == 1
    assert len(parts.get('plate', [])) == 1 and 'hand_L' in parts and 'hand_R' in parts, rep['parts']
    keep = np.ones(len(tier.T), bool)
    removed = {}
    for kind in ('rod', 'snake', 'collar'):
        for c in parts[kind]:
            keep &= tl != c
            ti, bw = samples(tier.P, tier.T[tl == c], 0.003)
            removed.setdefault(kind, []).append(np.einsum('kj,kjd->kd', bw, tier.P[tier.T[tl == c][ti]]))
    # wrist cuffs
    cuffs(tier, tl, parts, main_c, rep)
    # tail: edge rings from the open end
    body = keep & (tl == main_c)
    loops, actual = boundary_loops(w, tier.T[body])
    WP = np.zeros((w.max() + 1, 3))
    WP[w] = tier.P
    tail_loops = [lp for lp in loops if WP[lp, 0].mean() < -1.1 and WP[lp, 1].mean() < 0.3]
    head_loops = [lp for lp in loops if WP[lp, 1].mean() > 1.4]
    rep['open_loops'] = {'tail': [len(x) for x in tail_loops], 'head': [len(x) for x in head_loops],
                         'other': [len(x) for x in loops if x not in tail_loops and x not in head_loops]}
    F = w[tier.T[body]]
    E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], axis=1)
    u = np.unique(E, axis=0)
    n = w.max() + 1
    G = coo_matrix((np.ones(len(u)), (u[:, 0], u[:, 1])), shape=(n, n))
    ring = dijkstra(G, directed=False, indices=[v for lp in tail_loops for v in lp], unweighted=True).min(0)
    cut = (ring[w[tier.T]] < CUT_RING).any(1) & body
    keep &= ~cut
    rep['tail_cut_triangles'] = int(cut.sum())
    body = keep & (tl == main_c)
    loops, actual = boundary_loops(w, tier.T[body])
    tail_loops = [lp for lp in loops if WP[lp, 0].mean() < -1.05 and WP[lp, 1].mean() < 0.3]
    assert len(tail_loops) == 1, [len(x) for x in tail_loops]
    rim_w = tail_loops[0]
    rim = np.array([actual[x] for x in rim_w])
    c0 = tier.P[rim].mean(0)
    behind = np.flatnonzero(ring == CUT_RING + 2)
    ax = unit(c0 - WP[behind].mean(0))
    r0 = float(np.linalg.norm(tier.P[rim] - c0, axis=1).mean())
    Lc = TAPER * r0
    nr = len(rim)
    rel = tier.P[rim] - c0
    rel_r = rel - np.outer(rel @ ax, ax)
    rings_pos = []
    for k in range(TAPER_RINGS + 1):
        phi = k / (TAPER_RINGS + 1) * np.pi / 2
        rings_pos.append(c0 + np.outer(np.full(nr, np.sin(phi) * Lc), ax) + rel * np.cos(phi))
    tip = c0 + ax * Lc
    cap_pos = np.vstack(rings_pos + [tip[None]])
    # unrolled coordinates: arc length from the tip along each column
    e1 = unit(rel_r[0])
    e2 = np.cross(ax, e1)
    theta = np.arctan2(rel_r @ e2, rel_r @ e1)
    cols = np.stack(rings_pos + [np.tile(tip, (nr, 1))])          # (K+2) x nr x 3
    seg = np.linalg.norm(np.diff(cols, axis=0), axis=2)
    s_tip = np.vstack([np.cumsum(seg[::-1], axis=0)[::-1], np.zeros((1, nr))])  # arc length to the tip
    s_rim_total = s_tip[0]
    cap_xy = np.vstack([np.c_[s_tip[k] * np.cos(theta), s_tip[k] * np.sin(theta)] for k in range(TAPER_RINGS + 1)]
                       + [np.zeros((1, 2))])
    cap_tris = []
    for k in range(TAPER_RINGS):
        for i in range(nr):
            j = (i + 1) % nr
            a, b, c, d = k * nr + i, k * nr + j, (k + 1) * nr + i, (k + 1) * nr + j
            cap_tris += [(b, a, c), (b, c, d)]
    ctr = (TAPER_RINGS + 1) * nr
    for i in range(nr):
        j = (i + 1) % nr
        cap_tris.append((TAPER_RINGS * nr + j, TAPER_RINGS * nr + i, ctr))
    cap_tris = np.array(cap_tris)
    # cap normals: area-weighted, the rim ring keeps the tail's
    cn = np.zeros_like(cap_pos)
    fnr = np.cross(cap_pos[cap_tris[:, 1]] - cap_pos[cap_tris[:, 0]], cap_pos[cap_tris[:, 2]] - cap_pos[cap_tris[:, 0]])
    for k in range(3):
        np.add.at(cn, cap_tris[:, k], fnr)
    cn = unit(cn)
    rep_dot = float(cn[-1] @ ax)
    cn[:nr] = tier.N[rim]
    cap_src = np.r_[np.tile(rim, TAPER_RINGS + 1), rim[0]]
    # chart for the cap
    H, Wd = maps['basecolor'].shape[:2]
    kept_uv = tier.UV[tier.T[keep]]
    busy = coverage(kept_uv.astype(np.float32), H, Wd)
    near_tail = body & (np.linalg.norm(tier.P[tier.T].mean(1) - c0, axis=1) < 0.25)
    dens = density(tier.P, tier.UV, tier.T[near_tail])
    rr = s_rim_total.max()
    free = ndimage.distance_transform_edt(np.pad(~busy, 1, constant_values=False))[1:-1, 1:-1]
    scale = min(1.0, 0.97 * (free.max() - 6) / (rr * dens * Wd * 1.05))
    dcap = dens * scale
    half = rr * dcap * Wd
    cand = np.argwhere(free >= half * 1.05 + 6)
    cy, cx = cand[np.argmin(free[cand[:, 0], cand[:, 1]])]
    uv_c = np.array([(cx + 0.5) / Wd, (cy + 0.5) / H])
    cap_uv = uv_c + cap_xy * dcap
    rep['tail_cap'] = {'rim': int(nr), 'radius_m': round(r0, 3), 'length_m': round(Lc, 3),
                       'chart_px': [int(cx), int(cy)], 'chart_radius_px': round(float(half), 1),
                       'density_scale': round(float(scale), 2),
                       'tip_normal_along_axis': round(rep_dot, 3)}
    yy, xx = np.ogrid[:H, :Wd]
    busy |= (xx - cx) ** 2 + (yy - cy) ** 2 <= (half + 8) ** 2
    # paint the cap: unrolled mirror of the tail behind the rim
    tail_tris = tier.T[body & (np.linalg.norm(tier.P[tier.T].mean(1) - c0, axis=1) < 0.4)]
    ti, bw = samples(tier.P, tail_tris, 0.002)
    sp = np.einsum('kj,kjd->kd', bw, tier.P[tail_tris[ti]])
    suv = np.einsum('kj,kjd->kd', bw, tier.UV[tail_tris[ti]])
    srel = sp - c0
    sdep = -(srel @ ax)
    srad = srel - np.outer(srel @ ax, ax)
    sth = np.arctan2(srad @ e2, srad @ e1)
    ok = (sdep > -0.005) & (sdep < 1.6 * rr)
    sth, sdep, suv = sth[ok], sdep[ok], suv[ok]
    key = np.c_[np.r_[sth, sth - 2 * np.pi, sth + 2 * np.pi] * r0, np.tile(sdep, 3)]
    tree = cKDTree(key)
    suv3 = np.vstack([suv] * 3)

    def cap_lookup(q):
        rel_q = q - c0
        h = rel_q @ ax
        rad = rel_q - np.outer(h, ax)
        th = np.arctan2(rad @ e2, rad @ e1)
        # arc length from the rim on the ellipse: phi from the height
        phi = np.arcsin(np.clip(h / Lc, 0, 1))
        s_from_rim = np.interp(phi, np.linspace(0, np.pi / 2, 64),
                               np.r_[0, np.cumsum(np.hypot(np.diff(np.sin(np.linspace(0, np.pi / 2, 64))) * Lc,
                                                          np.diff(np.cos(np.linspace(0, np.pi / 2, 64))) * r0))])
        _, i = tree.query(np.c_[th * r0, s_from_rim])
        return suv3[i]
    P3 = cap_pos[cap_tris]
    UV3 = cap_uv[cap_tris]
    paint_by_lookup(maps, P3, UV3, cap_lookup)
    cap_ids = tier.add_verts(cap_src, cap_pos, cn, cap_uv)
    new_tris = [cap_ids[cap_tris]]
    # the fluke plate onto the taper's axis
    plate_c = parts['plate'][0]
    pv = np.unique(tier.T[tl == plate_c])
    pc = tier.P[pv].mean(0)
    _, _, vt = np.linalg.svd(tier.P[pv] - pc)
    pn = vt[2]
    q = c0 + ax * 0.5 * Lc
    shift = ((q - pc) @ pn) * pn
    tier.P[pv] += shift
    rep['plate_shift_m'] = np.round(shift, 4).tolist()
    # head: ear-fill the scalp crack
    body_now = keep & (tl == main_c)
    loops, actual = boundary_loops(w, tier.T[body_now])
    head_loops = [lp for lp in loops if WP[lp, 1].mean() > 1.4]
    nrm_w = np.zeros((w.max() + 1, 3))
    np.add.at(nrm_w, w, tier.N[:len(w)])
    nrm_w = unit(nrm_w + 1e-12)
    fill3, fill_src, fill_nrm = [], [], []
    # the loop's inside is mostly covered already (the scalp sheet overlaps the cut): the least-perimeter fill of
    # either running direction, each triangle facing away from the head's centre, keeps only the triangles that show
    # from outside (a ray out from one of 7 points on it meets no head surface within 3 cm): the see-through gaps
    head_c = tier.jp['Head'] + np.array([0, 0.07, 0])
    head_tris = tier.P[tier.T[body_now & (tier.P[tier.T].mean(1)[:, 1] > 1.35)]]
    bary = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 1], [2, 1, 2], [1, 2, 2]], float)
    bary /= bary.sum(1, keepdims=True)
    n_all = 0
    for lp in head_loops:
        cands = [ear_fill(WP, lp, nrm_w), ear_fill(WP, lp[::-1], nrm_w)]
        per = [sum(np.linalg.norm(WP[a] - WP[b]) + np.linalg.norm(WP[b] - WP[c]) + np.linalg.norm(WP[c] - WP[a])
                   for a, b, c in tr) for tr in cands]
        for a, b, c in cands[int(np.argmin(per))]:
            n_all += 1
            ids = [actual[a], actual[b], actual[c]]
            X = tier.P[ids]
            nt = np.cross(X[1] - X[0], X[2] - X[0])
            if np.linalg.norm(nt) < 1e-10:
                continue
            nt = nt / np.linalg.norm(nt)
            if nt @ (X.mean(0) - head_c) < 0:
                ids, X, nt = ids[::-1], X[::-1], -nt
            shown = False
            for q in bary @ X:
                h = ray_hits(q + nt * 5e-4, nt, head_tris)
                if not np.any(h[~np.isnan(h)] < 0.03):
                    shown = True
                    break
            if shown:
                fill3.append(X)
                fill_src.append(ids)
                fill_nrm.append(np.tile(nt, (3, 1)) * 0.5 + tier.N[ids] * 0.5)
    rep['head_fill_triangles'] = {'triangulated': n_all, 'shown_kept': len(fill3)}
    if fill3:
        fill3 = np.array(fill3)
        head_near = body_now & (tier.P[tier.T].mean(1)[:, 1] > 1.35)
        dens_h = density(tier.P, tier.UV, tier.T[head_near])
        fuv = tri_charts(tier, fill3, dens_h, busy)
        look = surface_lookup(tier.P, tier.UV, tier.T[head_near])
        paint_by_lookup(maps, fill3, fuv, look)
        ids = tier.add_verts(np.array(fill_src).reshape(-1), fill3.reshape(-1, 3), np.array(fill_nrm).reshape(-1, 3),
                             fuv.reshape(-1, 2))
        new_tris.append(ids.reshape(-1, 3))
        rep['head_fill_area_cm2'] = round(float(0.5 * np.linalg.norm(np.cross(fill3[:, 1] - fill3[:, 0],
                                                                                 fill3[:, 2] - fill3[:, 0]),
                                                                        axis=1).sum() * 1e4), 2)
    # paint under the removed parts: clone fill
    kept_T = tier.T[:len(keep)][keep]
    for kind, pts in removed.items():
        pts = np.vstack(pts)
        masks, charts = {}, {}
        for name, img in maps.items():
            mk, ch = cf.target_mask(tier.P, tier.UV, kept_T, pts, img.shape[0], img.shape[1], REACH[kind])
            masks[name], charts[name] = mk, ch
        rep[f'clone_{kind}'] = cf.fill(maps, masks, charts, steps=(1.0, 1.4, 1.9, 2.6, 3.5, 4.5, 6.0),
                                       tile=24 if kind == 'collar' else None, tone=('basecolor',))
    # C: forked fluke
    if tier_id == 'c':
        plate_t = np.flatnonzero(tl == plate_c)
        new_tris.append(np.array(fork_plate(tier, plate_t, rep)))
        keep &= tl != plate_c
        rep['sash_texels'] = paint_sash(maps['basecolor'])
    # assemble
    allT = np.vstack([tier.T[:len(keep)][keep]] + [np.asarray(x, np.int64) for x in new_tris])
    used = np.unique(allT)
    remap = np.full(len(tier.P), -1)
    remap[used] = np.arange(len(used))
    allT = remap[allT]
    g, a = tier.g, tier.prim['attributes']
    g.set_accessor(a['POSITION'], tier.P[used].astype(np.float32))
    g.set_accessor(a['NORMAL'], unit(tier.N[used]).astype(np.float32))
    g.set_accessor(a['TEXCOORD_0'], tier.UV[used].astype(np.float32))
    g.set_accessor(a['JOINTS_0'], tier.J[used])
    g.set_accessor(a['WEIGHTS_0'], tier.W[used])
    acc = tier.g.doc['accessors'][tier.prim['indices']]
    acc['componentType'] = 5123 if len(used) < 65535 else 5125
    g.set_accessor(tier.prim['indices'], allT.reshape(-1))
    g.save(out_glb)
    for k, img in maps.items():
        Image.fromarray(img).save(f'{maps_out}_{k}.png')
    rep.update({'triangles': int(len(allT)), 'vertices': int(len(used)), 'out': out_glb})
    txt = json.dumps(rep, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    if rep_path:
        open(rep_path, 'w').write(txt)
    print(txt)


if __name__ == '__main__':
    main()
