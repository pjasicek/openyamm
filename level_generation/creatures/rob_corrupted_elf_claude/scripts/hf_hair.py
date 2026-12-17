"""Head-fix lane (2026-12-12): tier A's new hair, built on our own head shell instead of Meshy's cap (the installed
cap was Meshy's hair volume squeezed toward the skull: its outside and underside crossed into ribbon strips with torn
edges and black slits).

1. The head shell (hf_extract_head.py head.npz), welded, smooth vertex normals.
2. The hair region on it: above the hairline H(phi) and above the hem B(phi), phi the azimuth round the head's
   vertical axis (0 = front, +-90 = the ears, 180 = back). Triangles are cut exactly along both lines (clean edges).
3. --subdiv midpoint subdivisions with Phong-curved midpoints (smooth silhouette).
4. Offset along the normals: --edge at the hairline growing to --full 1.5 cm in (the hairline lies on the skin).
5. Drape: behind the ears (phi past --drape-phi) and below the occiput (--occ) the hair hangs instead of hugging the
   neck: its horizontal distance from the axis is at least the head's width at the occiput for that azimuth (plus the
   offset), tapered --taper toward the hem.
6. Solid: an inner surface --thick inside, a rim on every open edge (no see-through edges, no backface slits).
Writes <out npz>: P, T (welded, outward winding), kind per triangle (0 outer, 1 inner, 2 rim), and <out>_info.json.
Usage: hf_hair.py <head npz> <out npz> [--subdiv 1] [--edge 0.0006] [--full 0.006] [--thick 0.004] [--occ 1.47]
       [--hem 1.385] [--taper 0.10] [--x0 -0.007] [--zc 0.015] [--front 1.530] [--drape-phi 100]"""
import argparse
import json
import math

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('head')
ap.add_argument('out')
ap.add_argument('--subdiv', type=int, default=1)
ap.add_argument('--edge', type=float, default=0.0006)
ap.add_argument('--full', type=float, default=0.006)
ap.add_argument('--thick', type=float, default=0.004)
ap.add_argument('--occ', type=float, default=1.47)
ap.add_argument('--hem', type=float, default=1.385)
ap.add_argument('--taper', type=float, default=0.10)
ap.add_argument('--x0', type=float, default=-0.007)
ap.add_argument('--zc', type=float, default=0.015)
ap.add_argument('--front', type=float, default=1.530)
ap.add_argument('--drape-phi', type=float, default=100.0)
ap.add_argument('--row', type=float, default=0.012)
ap.add_argument('--hem-side', type=float, default=1.40)
ap.add_argument('--lean', type=float, default=0.0)
ap.add_argument('--body', default='')
ap.add_argument('--body-clear', type=float, default=0.005)
ap.add_argument('--back', type=float, default=0.032)
ap.add_argument('--back-y', type=float, default=1.495)
ap.add_argument('--back-h', type=float, default=0.085)
ap.add_argument('--clear', type=float, default=0.006)
ap.add_argument('--hairline', default='0:F,35:F-0.002,60:1.515,75:1.506,95:1.500,108:1.470,122:1.400,180:1.300')
a = ap.parse_args()


def weld(P, T, eps=1e-5):
    _, first, inv = np.unique(np.round(P / eps).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    T = inv[T]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
    return P[first], T, first


def vnormals(P, T):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, T[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def azim(P):
    return np.degrees(np.arctan2(P[:, 0] - a.x0, P[:, 2] - a.zc))


HL = []
for kv in a.hairline.split(','):
    k, v = kv.split(':')
    v = v.replace('F', str(a.front))
    HL.append((float(k), eval(v)))  # noqa: S307 (own constant expressions)
HLx = np.array([k for k, _ in HL])
HLy = np.array([v for _, v in HL])


def f_hairline(P):
    return P[:, 1] - np.interp(np.abs(azim(P)), HLx, HLy)


def f_hem(P):
    return P[:, 1] - a.hem


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def clip(P, N, T, fun):
    """Keep the part of the mesh where fun(P) > 0; triangles crossing the zero line are cut along it (new vertices
    shared per edge, positions and normals interpolated)."""
    s = fun(P)
    P, N = list(P), list(N)
    s = list(s)
    cache = {}

    def cut(i, j):
        key = (min(i, j), max(i, j))
        if key not in cache:
            t = s[i] / (s[i] - s[j])
            p = P[i] + t * (P[j] - P[i])
            n = N[i] + t * (N[j] - N[i])
            P.append(p)
            N.append(n / np.linalg.norm(n))
            s.append(0.0)
            cache[key] = len(P) - 1
        return cache[key]

    out = []
    for t in T:
        inside = [s[v] > 0 for v in t]
        c = sum(inside)
        if c == 3:
            out.append(list(t))
        elif c == 0:
            continue
        else:
            # rotate so that the odd vertex is first
            for r in range(3):
                tt = [t[(r + k) % 3] for k in range(3)]
                ii = [inside[(r + k) % 3] for k in range(3)]
                if (c == 1 and ii[0]) or (c == 2 and not ii[0]):
                    break
            v0, v1, v2 = tt
            m01, m02 = cut(v0, v1), cut(v0, v2)
            if c == 1:
                out.append([v0, m01, m02])
            else:
                out.append([m01, v1, v2])
                out.append([m01, v2, m02])
    P, N = np.array(P), np.array(N)
    T = np.array(out, int)
    used = np.unique(T)
    remap = -np.ones(len(P), int)
    remap[used] = np.arange(len(used))
    return P[used], N[used], remap[T]


def subdivide(P, N, T):
    cache = {}
    P, N = list(P), list(N)

    def mid(i, j):
        key = (min(i, j), max(i, j))
        if key not in cache:
            pi, pj, ni, nj = P[i], P[j], N[i], N[j]
            m = 0.5 * (pi + pj)
            # Phong tessellation: average of the midpoint's projections on both end tangent planes
            qi = m - np.dot(m - pi, ni) * ni
            qj = m - np.dot(m - pj, nj) * nj
            m = 0.25 * m + 0.75 * 0.5 * (qi + qj)
            n = ni + nj
            P.append(m)
            N.append(n / np.linalg.norm(n))
            cache[key] = len(P) - 1
        return cache[key]

    out = []
    for v0, v1, v2 in T:
        a01, a12, a20 = mid(v0, v1), mid(v1, v2), mid(v2, v0)
        out += [[v0, a01, a20], [a01, v1, a12], [a20, a12, v2], [a01, a12, a20]]
    return np.array(P), np.array(N), np.array(out, int)


h = np.load(a.head)
P0, T0, first = weld(h['P'].astype(float), h['T'].astype(int))
N0 = vnormals(P0, T0)
HEAD_P, HEAD_T = P0, T0

# crown: the head shell above the hairline (front, temples, over the ears) and above the nape line (behind the ears)
P, N, T = clip(P0, N0, T0, f_hairline)
for _ in range(a.subdiv):
    P, N, T = subdivide(P, N, T)
N = vnormals(P, T) * 0.5 + N * 0.5
N /= np.linalg.norm(N, axis=1, keepdims=True)
fl = f_hairline(P)
phi = azim(P)
# thin at the front and side hairline (the hair lies on the skin there), full along the nape where the curtain hangs
w_full = np.maximum(smoothstep(0.0, 0.015, fl), smoothstep(a.drape_phi - 6, a.drape_phi + 4, np.abs(phi)))
t = a.edge + (a.full - a.edge) * w_full
# the base skull is flat at the back (its old hair box carried the volume): the hair rounds it out, up to --back m
# behind the occiput, fading toward the sides and the crown
yb = (P[:, 1] - a.back_y) / a.back_h
t = t + a.back * smoothstep(70, 150, np.abs(phi)) * np.clip(1 - yb * yb, 0, 1) ** 1.5
Q = P + N * t[:, None]
SKIN = P + N * np.minimum(0.5 * t, 0.0012)[:, None]   # the crown underside lies on the skin (solid, no cavity)

# curtain: from the crown's open edge behind the ears (|phi| >= drape_phi) straight down to the hem, tapered
e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
es = np.sort(e, axis=1)
u, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True)
bnd = e[cnt[inv] == 1]
on_nape = np.abs(phi) >= a.drape_phi
nape_edges = bnd[on_nape[bnd[:, 0]] & on_nape[bnd[:, 1]]]
cols = {}
Qs = list(Q)
rows = max(2, int(round((Q[on_nape, 1].mean() - a.hem) / a.row)))


def hem_at(ph):
    """The hem: --hem at the back centre, rising to --hem-side behind the ears (the hair ends in a soft point)."""
    return a.hem + (a.hem_side - a.hem) * float(smoothstep(165, 105, abs(ph)))


def column(i):
    if i not in cols:
        q0 = Q[i]
        ph = math.degrees(math.atan2(q0[0] - a.x0, q0[2] - a.zc))
        y1 = hem_at(ph)
        ids = [i]
        for k in range(1, rows + 1):
            s = k / rows
            y = q0[1] + (y1 - q0[1]) * s
            # narrower toward the hem (width only: the depth is kept, then cleared off the body below)
            x = a.x0 + (q0[0] - a.x0) * (1 - a.taper * s)
            Qs.append(np.array([x, y, q0[2] - a.lean * s]))
            ids.append(len(Qs) - 1)
        cols[i] = ids
    return cols[i]


curtain = []
for i, j in nape_edges:
    ci, cj = column(i), column(j)
    for k in range(rows):
        curtain.append([cj[k], ci[k], ci[k + 1]])
        curtain.append([cj[k], ci[k + 1], cj[k + 1]])
Q = np.array(Qs)
T = np.concatenate([T, np.array(curtain, int).reshape(-1, 3)])
kind_outer = np.concatenate([np.zeros(len(T) - len(curtain), int), np.full(len(curtain), 3)])
# keep the curtain off the neck: any curtain vertex closer than --clear to the head shell is moved out radially
bary = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]])
from scipy.spatial import cKDTree  # noqa: E402
HS = np.einsum('kb,tbc->tkc', bary, HEAD_P[HEAD_T]).reshape(-1, 3)
cur_v = np.unique(np.array(curtain, int))
cur_v = cur_v[cur_v >= len(P)]
d, _ = cKDTree(HS).query(Q[cur_v])
moved = 0
for vi, dd in zip(cur_v, d):
    if dd < a.clear:
        q = Q[vi]
        r = math.hypot(q[0] - a.x0, q[2] - a.zc)
        f = (r + (a.clear - dd)) / r
        Q[vi, 0] = a.x0 + (q[0] - a.x0) * f
        Q[vi, 2] = a.zc + (q[2] - a.zc) * f
        moved += 1
# keep the curtain off the body (collar, cloak, back; --body npz: P, T): a curtain vertex within --body-clear of the
# body surface (signed along the nearest body face's normal; inside counts) is moved out along that normal, the moves
# spread down the column (rows below follow), three rounds
body_moved = 0
# the curtain lies over the collar, cloak and back: the body's back-most surface per (x, y) (a depth map seen from
# behind, 2 mm cells, --body npz: P, T) and every curtain vertex at least --body-clear behind it; a move is carried down
# the column (the rows below follow), then the columns are smoothed a little
if a.body:
    bd = np.load(a.body)
    BP, BT = bd['P'].astype(float), bd['T'].astype(int)
    cb = BP[BT].mean(1)
    BT = BT[(np.abs(cb[:, 0] - a.x0) < 0.2) & (cb[:, 1] > 1.2) & (cb[:, 1] < 1.6)]
    cell = 0.002
    x_lo, y_lo = a.x0 - 0.2, 1.2
    nx, ny = int(0.4 / cell) + 1, int(0.4 / cell) + 1
    zmap = np.full((ny, nx), np.inf)
    for t in BT:
        p = BP[t]
        i0, i1 = int((p[:, 0].min() - x_lo) / cell), int((p[:, 0].max() - x_lo) / cell) + 1
        j0, j1 = int((p[:, 1].min() - y_lo) / cell), int((p[:, 1].max() - y_lo) / cell) + 1
        i0, j0 = max(i0, 0), max(j0, 0)
        i1, j1 = min(i1, nx - 1), min(j1, ny - 1)
        if i0 > i1 or j0 > j1:
            continue
        xs, ys = np.meshgrid(x_lo + np.arange(i0, i1 + 1) * cell, y_lo + np.arange(j0, j1 + 1) * cell)
        (x0_, y0_, z0_), (x1_, y1_, z1_), (x2_, y2_, z2_) = p
        den = (y1_ - y2_) * (x0_ - x2_) + (x2_ - x1_) * (y0_ - y2_)
        if abs(den) < 1e-14:
            continue
        l0 = ((y1_ - y2_) * (xs - x2_) + (x2_ - x1_) * (ys - y2_)) / den
        l1 = ((y2_ - y0_) * (xs - x2_) + (x0_ - x2_) * (ys - y2_)) / den
        l2 = 1 - l0 - l1
        ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        z = l0 * z0_ + l1 * z1_ + l2 * z2_
        sub = zmap[j0:j1 + 1, i0:i1 + 1]
        upd = ins & (z < sub)
        sub[upd] = z[upd]

    def zback(q):
        i, j = int(round((q[0] - x_lo) / cell)), int(round((q[1] - y_lo) / cell))
        win = zmap[max(j - 2, 0):j + 3, max(i - 2, 0):i + 3]
        return win.min()

    for i, ids in cols.items():
        carry = 0.0
        for vi in ids[1:]:
            Q[vi, 2] -= carry
            zb = zback(Q[vi])
            if np.isfinite(zb) and Q[vi, 2] > zb - a.body_clear:
                mv = Q[vi, 2] - (zb - a.body_clear)
                Q[vi, 2] -= mv
                carry += mv
                body_moved += 1
    # smooth the moved depth along each column (no kinks), never back into the body
    for i, ids in cols.items():
        z = Q[ids, 2].copy()
        for _ in range(3):
            z[1:-1] = 0.25 * z[:-2] + 0.5 * z[1:-1] + 0.25 * z[2:]
        Q[ids[1:], 2] = np.minimum(z[1:], Q[ids[1:], 2])

# solid: inner surface, rim on every open edge
NQ = vnormals(Q, T)
inner = Q - NQ * a.thick
inner[:len(SKIN)] = SKIN
n = len(Q)
e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
es = np.sort(e, axis=1)
u, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True)
bnd = e[cnt[inv] == 1]
rim = []
for i, j in bnd:
    rim.append([j, i, n + i])
    rim.append([j, n + i, n + j])
PP = np.concatenate([Q, inner])
TT = np.concatenate([T, T[:, ::-1] + n, np.array(rim, int).reshape(-1, 3)])
kind = np.concatenate([kind_outer, np.ones(len(T), int), np.full(len(rim), 2)])
np.savez_compressed(a.out, P=PP, T=TT, kind=kind)
info = {'crown_tris': int((kind == 0).sum()), 'curtain_tris': int((kind == 3).sum()), 'tris': int(len(TT)),
        'curtain_rows': rows, 'curtain_columns': len(cols), 'moved_off_neck': moved, 'body_moves': body_moved,
        'boundary_edges': int(len(bnd)), 'bbox': [PP.min(0).round(4).tolist(), PP.max(0).round(4).tolist()],
        'args': vars(a)}
json.dump(info, open(a.out.replace('.npz', '_info.json'), 'w'), indent=1)
print(json.dumps(info)[:420])
