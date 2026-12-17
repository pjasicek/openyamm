"""Glaive for tiers B and C (Maestro's xm1206/xm1207), built from L1's profile master, no Meshy.

Source: references_hd/prop_glaive/01_profile_full.png (4096x1024, flat #808080, shaft horizontal, butt left, the
broad crescent blade up). The image is both the shape and the texture:
  - shaft, butt cap, collar and socket: a turned solid from the image's radius profile below the shaft axis (where a
    blade hides the socket, the smaller neighbouring radius);
  - top spike: a four-sided diamond loft, thickness 0.75 of its width (03_head_edge.png reads 0.72-0.78);
  - the two blade lobes (crescent up, hook down): their traced outlines, a knife edge on the outline and a bevel up
    to a flat face of half-thickness HALF_T, roots sunk into the socket;
  - UVs: every vertex at its own place in the profile image (turned parts by their silhouette height), so the
    master's paint, light edge band and collar sit where they were drawn. The back face uses the same pixels
    (04_head_back.png is the exact mirror of 02).
Frame: the installed halberd's (mm6_gua_halberd.glb on Xbase): the shaft on its shaft axis, butt on its butt, the
crescent towards the halberd's axe side (the chop leads with it), the shaft radius the halberd's (the fist was solved
on it), length LENGTH along the axis (the image's other proportions kept).
LODs: four meshes, the first with extras.openyamm_lods [1, 2, 3], as the halberd.

Usage: build_glaive.py <prop_glaive dir> <halberd.glb> <out.glb> <report.json>"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit_spear import mesh_points, shaft_frame  # noqa: E402
from glb import Glb  # noqa: E402

REFS, HAL, OUT, REPORT = sys.argv[1:5]
LENGTH_IMG = 1.95             # m, the master's butt to tip at the scale v1 was built (the head and grip keep it)
EXT_M = 0.11                  # m of plain shaft added above the butt cap (r1 asked 0.20 for 2.15 m; with the grip
                              # kept, 0.20 put the butt 67 mm into the floor in Standing, prop_floor_probe.py; 0.11
                              # leaves it 20 mm above in Standing and 3 mm in Hit: 2.06 m, Maestro 2.0-2.3)
INSERT_AT = 1000              # master column after the butt cap (cap x 672-913) where the added shaft goes in
DARK_FROM = 0.53              # of the length from the butt: dark iron from here up to the collar (Maestro's frames)
RING2_AT = 0.37               # of the length from the butt: second thin yellow-green ring, half the collar's width
FERRULE_PX, FERRULE_R = 10, 1.12   # the small step where the dark iron starts: length (px) and radius factor
BLADE_W = 1.10                # the blade lobes' reach off the socket, x (r1: about 10 % narrow)
BLADE_DARK = 50 / 63          # the blade's dark face from #3f3f40 to about #323233 (r1); the light edge band kept
HALF_T = 0.003                # m, blade half-thickness at the flat
BEVEL_PX = 20                 # px, knife bevel width (the master's light edge band)
TEX = (2048, 512)
LODS = [dict(blade_tol=1.6, turn_tol=1.2, sides=8, bevel=True),
        dict(blade_tol=3.5, turn_tol=2.0, sides=6, bevel=True),
        dict(blade_tol=7.0, turn_tol=3.0, sides=5, bevel=False),
        dict(blade_tol=13.0, turn_tol=6.0, sides=4, bevel=False)]

im0 = np.asarray(Image.open(f'{REFS}/01_profile_full.png').convert('RGB')).astype(int)
_c = np.flatnonzero((np.abs(im0 - 128).max(2) >= 10).any(0))
SA = LENGTH_IMG / (int(_c.max()) - int(_c.min()))       # m per px along the axis, blade and spike across (v1's)
EXT_PX = int(round(EXT_M / SA))
# the added shaft: the plain pale columns just after INSERT_AT, repeated (the butt cap stays at the butt)
im = np.concatenate([im0[:, :INSERT_AT], im0[:, INSERT_AT:INSERT_AT + EXT_PX], im0[:, INSERT_AT:]], axis=1)
HH, WW = im.shape[:2]
fg = np.abs(im - 128).max(2) >= 10
lab, n = ndimage.label(fg)
sizes = ndimage.sum(fg, lab, range(1, n + 1))
fg = np.isin(lab, 1 + np.flatnonzero(sizes >= 500))
# the paint's shading crosses the background grey in places (1-2 px lines along the shaft): close small gaps
fg = ndimage.binary_closing(fg, structure=np.ones((5, 1)), border_value=0) | fg
fg = ndimage.binary_closing(fg, structure=np.ones((1, 5)), border_value=0) | fg
fg = ndimage.binary_fill_holes(fg)
cols = np.flatnonzero(fg.any(0))
X0, X1 = int(cols.min()), int(cols.max())
L_PX = X1 - X0
LENGTH = L_PX * SA                                      # 2.15 m

# shaft axis: mid line of the thin columns
xs_fit = np.arange(int(X0 + 0.1 * L_PX), int(X0 + 0.55 * L_PX))
mids, keep = [], []
for x in xs_fit:
    c = np.flatnonzero(fg[:, x])
    if len(c) and c.max() - c.min() < 60:
        mids.append((c.min() + c.max()) / 2); keep.append(x)
AX_B, AX_A = np.polyfit(np.array(keep), np.array(mids), 1)


def axis_y(x):
    return AX_A + AX_B * np.asarray(x, float)


def run_extent(x, sign):
    """distance from the axis to the end of the fg run that starts at the axis, going up (sign +1) or down (-1)."""
    y = int(round(axis_y(x)))
    if not fg[y, x]:
        return np.nan
    while 0 < y < HH - 1 and fg[y - sign, x]:
        y -= sign
    return abs(y - axis_y(x)) + 0.5


xs = np.arange(X0, X1 + 1)
r_up = np.array([run_extent(x, +1) for x in xs])
r_lo = np.array([run_extent(x, -1) for x in xs])
collar = ((im[..., 1] - im[..., 2] > 35) & (im[..., 0] - im[..., 2] > 25) & fg).sum(0)[xs] >= 4
R_SHAFT = float(np.nanmedian(np.minimum(r_up, r_lo)[(xs > X0 + 0.15 * L_PX) & (xs < X0 + 0.5 * L_PX)]))
r_turn = np.minimum(r_up, r_lo)
r_turn[(r_turn > 1.25 * R_SHAFT) & ~collar] = np.nan
# a hidden stretch takes the smaller of its two neighbours (the socket, not the collar)
bad = np.isnan(r_turn)
labs, nb = ndimage.label(bad)
for k in range(1, nb + 1):
    idx = np.flatnonzero(labs == k)
    left = r_turn[idx[0] - 1] if idx[0] > 0 else np.nan
    right = r_turn[idx[-1] + 1] if idx[-1] + 1 < len(xs) else np.nan
    r_turn[idx] = np.nanmin([left, right])
# the radius off the paint's edge noise, keeping its steps (cap, collar): a running median
r_turn = ndimage.median_filter(r_turn, size=15, mode='nearest')
COLLAR = (int(xs[collar].min()), int(xs[collar].max()))
X_DARK = int(round(X0 + DARK_FROM * L_PX))
X_RING2 = int(round(X0 + RING2_AT * L_PX))
fer = (xs >= X_DARK) & (xs < X_DARK + FERRULE_PX)
r_turn[fer] *= FERRULE_R
ST = shaft_frame(mesh_points(Glb(HAL)))['shaft_radius'] / R_SHAFT       # m per px for turned radii

# blade lobes: fg off the turned band, two big components (crescent up, hook down)
Y, Xg = np.mgrid[0:HH, 0:WW]
r_img = np.zeros(WW); r_img[xs] = r_turn
v_img = axis_y(Xg) - Y                                                  # up from the axis, px
off_band = fg & (np.abs(v_img) > r_img[None, :] + 1.5)
lab, n = ndimage.label(off_band)
sizes = ndimage.sum(off_band, lab, range(1, n + 1))
big = 1 + np.argsort(-sizes)[:2]
lobes = []
for k in big:
    m = lab == k
    sign = 1 if v_img[m].mean() > 0 else -1
    touch = (m & (sign * v_img > r_img[None, :] + 1.5) & (sign * v_img < r_img[None, :] + 4)).any(0)
    root = touch[None, :] & fg & (sign * v_img >= 0.35 * r_img[None, :]) & (sign * v_img <= r_img[None, :] + 2)
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m | root, iterations=1))
    lobes.append(dict(sign=sign, mask=m, cols=np.flatnonzero(m.any(0))))
lobes.sort(key=lambda d: -d['sign'])
X_SPIKE = int(max(l['cols'].max() for l in lobes)) + 4                 # round socket before, diamond spike after


def trace(mask):
    """Moore-neighbour outer boundary, ordered pixel (row, col) list."""
    rows, cs = np.nonzero(mask)
    k = np.lexsort((cs, rows))[0]
    start = (int(rows[k]), int(cs[k]))
    nb = [(0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)]
    p, back, out = start, (start[0], start[1] - 1), [start]
    for _ in range(10 ** 6):
        d0 = nb.index((back[0] - p[0], back[1] - p[1]))
        for i in range(1, 9):
            d = (d0 + i) % 8
            q = (p[0] + nb[d][0], p[1] + nb[d][1])
            if 0 <= q[0] < HH and 0 <= q[1] < WW and mask[q]:
                pd = (d0 + i - 1) % 8
                back = (p[0] + nb[pd][0], p[1] + nb[pd][1])
                p = q
                break
        if p == start:
            break
        out.append(p)
    return np.array(out, float)


def dp(points, tol, closed):
    def rec(a, b):
        seg = points[b] - points[a]
        ln = np.linalg.norm(seg)
        mid = points[a + 1:b]
        if not len(mid):
            return [a]
        if ln < 1e-9:
            d = np.linalg.norm(mid - points[a], axis=1)
        else:
            d = np.abs(np.cross(seg, mid - points[a])) / ln
        k = int(np.argmax(d))
        if d[k] > tol:
            return rec(a, a + 1 + k) + rec(a + 1 + k, b)
        return [a]
    if not closed:
        return rec(0, len(points) - 1) + [len(points) - 1]
    far = int(np.argmax(np.linalg.norm(points - points[0], axis=1)))
    ext = np.vstack([points, points[:1]])
    pts_save = points
    points = ext
    keep = rec(0, far) + rec(far, len(ext) - 1)
    points = pts_save
    return keep


def area2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def earclip(poly):
    idx, tris = list(range(len(poly))), []
    while len(idx) > 3:
        m, best = len(idx), None
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if area2(a, b, c) <= 1e-9:
                continue
            if any(area2(a, b, poly[j]) >= 0 and area2(b, c, poly[j]) >= 0 and area2(c, a, poly[j]) >= 0
                   for j in idx if j not in (i0, i1, i2)):
                continue
            e = np.array([np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)])
            q = area2(a, b, c) / (e.max() ** 2)                             # fattest ear first
            if best is None or q > best[0]:
                best = (q, k)
        if best is None:
            raise ValueError('ear clipping failed (self-intersecting outline)')
        k = best[1]
        tris.append((idx[k - 1], idx[k], idx[(k + 1) % m]))
        idx.pop(k)
    tris.append(tuple(idx))
    return tris


def simple(poly):
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        for j in range(i + 2, n):
            if (j + 1) % n == i:
                continue
            c, d = poly[j], poly[(j + 1) % n]
            if (area2(a, b, c) * area2(a, b, d) < 0) and (area2(c, d, a) * area2(c, d, b) < 0):
                return False
    return True


# outlines in (x, v) px, counter-clockwise, smoothed off the pixel staircase
OUTLINES = []
for lobe in lobes:
    b = trace(lobe['mask'])
    xv = np.stack([b[:, 1], axis_y(b[:, 1]) - b[:, 0]], 1)
    kern = np.ones(5) / 5
    xv = np.stack([np.convolve(np.r_[xv[-2:, i], xv[:, i], xv[:2, i]], kern, 'valid') for i in range(2)], 1)
    if np.sum(xv[:, 0] * np.roll(xv[:, 1], -1) - np.roll(xv[:, 0], -1) * xv[:, 1]) < 0:
        xv = xv[::-1]
    edt = ndimage.distance_transform_edt(lobe['mask'])
    OUTLINES.append(dict(xv=xv, edt=edt))

# frame
H = shaft_frame(mesh_points(Glb(HAL)))
A = H['axis']
BV = -H['blade']                                   # the halberd's axe side (halberd_plot.py): the crescent goes there
CV = np.cross(A, BV)
BUTT = H['centre'] + A * H['butt'] - A * EXT_PX * SA          # the added shaft goes below: head and grip stay
c0, c1 = X0 - 6, X1 + 7
rows_fg = np.flatnonzero(fg.any(1))
r0, r1 = int(rows_fg.min()) - 6, int(rows_fg.max()) + 7


def uv(x, y):
    return [(x + 0.5 - c0) / (c1 - c0), (y + 0.5 - r0) / (r1 - r0)]


def place(x, v_m, c_m):
    return BUTT + A * (x - X0) * SA + BV * v_m + CV * c_m


class Mesh:
    def __init__(self):
        self.p, self.n, self.t = [], [], []

    def tri(self, P, T, hint, N=None):
        P = [np.asarray(q, float) for q in P]
        g = np.cross(P[1] - P[0], P[2] - P[0])
        if np.linalg.norm(g) < 1e-12:
            return
        if g @ hint < 0:
            P, T = [P[0], P[2], P[1]], [T[0], T[2], T[1]]
            N = None if N is None else [N[0], N[2], N[1]]
            g = -g
        g = g / np.linalg.norm(g)
        for k in range(3):
            self.p.append(P[k]); self.t.append(T[k]); self.n.append(g if N is None else N[k])

    def quad(self, P, T, hint, N=None):
        self.tri([P[0], P[1], P[2]], [T[0], T[1], T[2]], hint, None if N is None else [N[0], N[1], N[2]])
        self.tri([P[0], P[2], P[3]], [T[0], T[2], T[3]], hint, None if N is None else [N[0], N[2], N[3]])


def build(cfg):
    M = Mesh()
    # turned part: butt to the spike
    sel = xs < X_SPIKE
    prof = np.stack([xs[sel].astype(float), r_turn[sel]], 1)
    keep = sorted(set(dp(prof, cfg['turn_tol'], False)))
    prof = prof[keep]
    COUNTS.append(('turned rings', len(prof)))
    S = cfg['sides']
    phis = np.arange(S) * 2 * np.pi / S
    ring = lambda x, r: [place(x, r * ST * np.cos(f), r * ST * np.sin(f)) for f in phis]
    rdir = [BV * np.cos(f) + CV * np.sin(f) for f in phis]
    ruv = lambda x, r: [uv(x, axis_y(x) - r * np.cos(f)) for f in phis]
    for (xa, ra), (xb, rb) in zip(prof[:-1], prof[1:]):
        Pa, Pb, Ta, Tb = ring(xa, ra), ring(xb, rb), ruv(xa, ra), ruv(xb, rb)
        for k in range(S):
            j = (k + 1) % S
            M.quad([Pa[k], Pa[j], Pb[j], Pb[k]], [Ta[k], Ta[j], Tb[j], Tb[k]], (rdir[k] + rdir[j]),
                   [rdir[k], rdir[j], rdir[j], rdir[k]])
    for (x, r), out in ((prof[0], -A), (prof[-1], A)):
        P, T, c = ring(x, r), ruv(x, r), place(x, 0, 0)
        for k in range(S):
            j = (k + 1) % S
            M.tri([c, P[k], P[j]], [uv(x, axis_y(x)), T[k], T[j]], out)
    # spike: diamond loft from X_SPIKE - 6 (inside the socket) to the tip
    sx = xs[xs >= X_SPIKE - 6].astype(float)
    w = ndimage.median_filter(np.nan_to_num((r_up[xs >= X_SPIKE - 6] + r_lo[xs >= X_SPIKE - 6]) / 2), size=9, mode='nearest')
    sp = np.stack([sx, w], 1)
    sp = sp[sorted(set(dp(sp, cfg['turn_tol'], False)))]
    sp[-1, 1] = 0.0
    COUNTS.append(('spike rings', len(sp)))
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    def dring(x, w_):
        return [place(x, a * w_ * SA, b * 0.75 * w_ * SA) for a, b in dirs]
    def duv(x, w_):
        return [uv(x, axis_y(x) - a * w_) for a, b in dirs]
    for (xa, wa), (xb, wb) in zip(sp[:-1], sp[1:]):
        Pa, Pb, Ta, Tb = dring(xa, wa), dring(xb, wb), duv(xa, wa), duv(xb, wb)
        for k in range(4):
            j = (k + 1) % 4
            hint = BV * (dirs[k][0] + dirs[j][0]) + CV * (dirs[k][1] + dirs[j][1])
            M.quad([Pa[k], Pa[j], Pb[j], Pb[k]], [Ta[k], Ta[j], Tb[j], Tb[k]], hint)
    P, T = dring(*sp[0]), duv(*sp[0])
    M.quad(P, T, -A)
    # blade lobes
    for ol in OUTLINES:
        xv = ol['xv']
        P = xv[dp(xv, cfg['blade_tol'], True)]
        n = len(P)
        COUNTS.append(('blade', n))
        e_prev = P - np.roll(P, 1, 0); e_next = np.roll(P, -1, 0) - P
        nin = np.stack([-e_prev[:, 1], e_prev[:, 0]], 1) / np.maximum(np.linalg.norm(e_prev, axis=1, keepdims=True), 1e-9) \
            + np.stack([-e_next[:, 1], e_next[:, 0]], 1) / np.maximum(np.linalg.norm(e_next, axis=1, keepdims=True), 1e-9)
        nin /= np.maximum(np.linalg.norm(nin, axis=1, keepdims=True), 1e-9)
        hw = np.zeros(n)
        for i in range(n):
            for k in np.arange(0, 3 * BEVEL_PX, 1.0):
                q = P[i] + nin[i] * k
                row, col = int(round(axis_y(q[0]) - q[1])), int(round(q[0]))
                if 0 <= row < HH and 0 <= col < WW:
                    hw[i] = max(hw[i], ol['edt'][row, col])
        if cfg['bevel']:
            scale = 1.0
            while True:
                d = np.minimum(BEVEL_PX * scale, 0.45 * hw)
                Q = P + nin * d[:, None]
                if simple(Q) or scale < 0.2:
                    break
                scale *= 0.8
            zq = HALF_T * np.clip(hw / BEVEL_PX, 0.25, 1.0)
            zp = np.zeros(n)
        else:
            Q, zq, zp = P, np.full(n, HALF_T), np.full(n, HALF_T)
        tris = earclip(Q)

        def pos(q, z):
            rr = r_img[int(round(q[0]))]                    # widened off the socket's surface, the root stays
            v = np.sign(q[1]) * (min(abs(q[1]), rr) + max(abs(q[1]) - rr, 0) * BLADE_W)
            return place(q[0], v * SA, z)
        tuvq = [uv(q[0], axis_y(q[0]) - q[1]) for q in Q]
        tuvp = [uv(q[0], axis_y(q[0]) - q[1]) for q in P]
        for s in (1, -1):
            for a, b, c in tris:
                M.tri([pos(Q[a], s * zq[a]), pos(Q[b], s * zq[b]), pos(Q[c], s * zq[c])], [tuvq[a], tuvq[b], tuvq[c]],
                      s * CV)
            for i in range(n):
                j = (i + 1) % n
                outward = -(BV * (nin[i][1] + nin[j][1]) + A * (nin[i][0] + nin[j][0]))
                if cfg['bevel']:
                    M.quad([pos(P[i], 0), pos(P[j], 0), pos(Q[j], s * zq[j]), pos(Q[i], s * zq[i])],
                           [tuvp[i], tuvp[j], tuvq[j], tuvq[i]], s * CV + 0.2 * outward)
                elif s == 1:
                    M.quad([pos(P[i], zp[i]), pos(P[j], zp[j]), pos(P[j], -zp[j]), pos(P[i], -zp[i])],
                           [tuvp[i], tuvp[j], tuvp[j], tuvp[i]], outward)
    return M


COUNTS = []
meshes = []
for c in LODS:
    meshes.append(build(c)); print('LOD parts', COUNTS); COUNTS.clear()

# paint (r1, from Maestro's frames): shaft dark iron from X_DARK up to the collar, a second thin yellow-green ring at
# X_RING2, the blade's dark face darker. Shaft pixels: the turned band, unsaturated and lighter than the blade metal.
paint = im.astype(float).copy()
lum = im.mean(2); sat = im.max(2) - im.min(2)
band = (np.abs(v_img) <= r_img[None, :] + 2) & fg
lobe_any = np.zeros_like(fg)
for l in lobes:
    lobe_any |= l['mask']
shaft_px = band & (sat < 30) & (lum >= 95)
sock = band & (Xg > COLLAR[1] + 40) & (Xg < X_SPIKE - 20) & (lum < 90)
IRON = im[sock].mean(0)
pale = shaft_px & (Xg > X0 + 0.2 * L_PX) & (Xg < X_DARK)
PALE_LUM = lum[pale].mean()
dark = (((np.abs(v_img) <= r_img[None, :] + 5) & fg) | (np.abs(v_img) <= r_img[None, :] + 1.5)) & (sat < 30) & ~(lobe_any & (lum < 100)) & (Xg >= X_DARK) & (Xg < COLLAR[0])   # edges too
paint[dark] = np.clip(IRON[None, :] * (lum[dark] / PALE_LUM)[:, None], 0, 255)
r_col = float(np.median(r_turn[(xs >= COLLAR[0]) & (xs <= COLLAR[1])]))
half = (COLLAR[1] - COLLAR[0] + 1) / 2
for x in range(int(round(X_RING2 - half / 2)), int(round(X_RING2 + half / 2))):
    sx = int(round(COLLAR[0] + (x - (X_RING2 - half / 2)) * 2))
    r_here = r_turn[x - X0]
    for y in range(int(axis_y(x) - r_here - 2), int(axis_y(x) + r_here + 3)):
        if not fg[y, x]:
            continue
        sy = int(round(axis_y(sx) + (y - axis_y(x)) * r_col / r_here))
        paint[y, x] = im[sy, sx]
bl = lobe_any & ~band & (lum < 100)
paint[bl] *= BLADE_DARK
im = np.clip(np.round(paint), 0, 255).astype(int)
Image.fromarray(im.astype(np.uint8)).save(os.path.splitext(OUT)[0] + '_painted_profile.png')

# texture: the master's crop, background filled from the nearest painted pixel, resized once
crop = im[r0:r1, c0:c1].astype(np.uint8)
cm = ndimage.binary_dilation(fg[r0:r1, c0:c1], iterations=2)
_, (iy, ix) = ndimage.distance_transform_edt(~cm, return_indices=True)
filled = crop[iy, ix]
tex = Image.fromarray(filled).resize(TEX, Image.LANCZOS)
buf = io.BytesIO(); tex.save(buf, 'PNG'); png = buf.getvalue()
tex.save(os.path.splitext(OUT)[0] + '_basecolor.png')

# GLB
blob, views, accs = bytearray(), [], []


def add(arr, typ, target=None):
    while len(blob) % 4:
        blob.append(0)
    raw = arr.tobytes()
    v = dict(buffer=0, byteOffset=len(blob), byteLength=len(raw))
    if target:
        v['target'] = target
    views.append(v); blob.extend(raw)
    a = dict(bufferView=len(views) - 1, componentType=5126 if arr.dtype == np.float32 else 5125, count=len(arr),
             type=typ)
    if typ == 'VEC3' and arr.dtype == np.float32:
        a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    accs.append(a)
    return len(accs) - 1


gl_meshes, stats = [], []
for i, M in enumerate(meshes):
    P = np.array(M.p, np.float32); N = np.array(M.n, np.float32); T = np.array(M.t, np.float32)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    # weld identical corners (position, normal, uv)
    key = np.round(np.hstack([P * 1e5, N * 1e3, T * 1e5])).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    P, N, T = P[first], N[first], T[first]
    I = inv.astype(np.uint32).ravel()
    prim = dict(attributes=dict(POSITION=add(P, 'VEC3', 34962), NORMAL=add(N, 'VEC3', 34962),
                                TEXCOORD_0=add(T, 'VEC2', 34962)), indices=add(I, 'SCALAR', 34963), material=0)
    m = dict(name='Glaive' if i == 0 else f'Glaive_LOD{i}', primitives=[prim])
    if i == 0:
        m['extras'] = dict(openyamm_lods=[1, 2, 3])
    gl_meshes.append(m)
    stats.append(dict(lod=i, triangles=len(I) // 3, vertices=len(P)))
while len(blob) % 4:
    blob.append(0)
img_view = dict(buffer=0, byteOffset=len(blob), byteLength=len(png))
blob.extend(png)
views.append(img_view)
while len(blob) % 4:
    blob.append(0)
doc = dict(asset=dict(version='2.0', generator='rob_soldier_claude/scripts/build_glaive.py'),
           scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Glaive', mesh=0)], meshes=gl_meshes,
           materials=[dict(name='Glaive', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0.0,
                                                                     roughnessFactor=0.5),
                           extras=dict(openyamm_specular=0.35))],
           textures=[dict(source=0, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987)],
           images=[dict(name='glaive_basecolor', mimeType='image/png', bufferView=len(views) - 1)],
           accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))])
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
with open(OUT, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
    f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
    f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(bytes(blob))

P0 = np.array(meshes[0].p)
t = (P0 - BUTT) @ A
rep = dict(length_m=LENGTH, px_along=L_PX, m_per_px=SA, added_shaft_px=EXT_PX, dark_from_x=X_DARK,
           ring2_x=X_RING2, iron_rgb=IRON.round(1).tolist(), shaft_radius_px=R_SHAFT, turned_m_per_px=ST,
           axis_line=[AX_A, AX_B], x_spike=X_SPIKE, collar_cols=[int(xs[collar].min()), int(xs[collar].max())],
           lobes=[dict(sign=l['sign'], cols=[int(l['cols'].min()), int(l['cols'].max())]) for l in lobes],
           extent_along_axis=[float(t.min()), float(t.max())],
           reach_axe_side_m=float(((P0 - BUTT) @ BV).max()), reach_back_m=float(-((P0 - BUTT) @ BV).min()),
           butt=BUTT.tolist(), axis=A.tolist(), axe_dir=BV.tolist(), lods=stats)
json.dump(rep, open(REPORT, 'w'), indent=1)
print(json.dumps(rep, indent=1))
