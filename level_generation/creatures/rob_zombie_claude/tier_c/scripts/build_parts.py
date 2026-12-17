"""Helmet and left boot of tier C (brief decisions 2 and 3), numpy, bind pose, glTF axes (Y up, +X left, +Z forward).
Sections of the base LOD0 (work/base_lod0.npz) by triangle slicing; every part a closed shell.

Helmet (rigid on B_Head): a shallow steel skull cap fitted to the skull: per height (BRIM..skull top) and azimuth
(36 sectors about the head axis) the head's own radius (sector maximum of the sliced skull), smoothed, + CAP (9 mm); the
crown 9 mm over the skull top; the brim line tilted: front BRIM_F (above the eyes, y 1.631 + lid), sides BRIM_S (above
the ear tops), back BRIM_B; a narrow brim flange (14 mm out, 4 mm thick); underside back to the skin and an inner fan
(inside the head). A strap band round the dome (18 mm high, 4 mm proud) and goggles on the front over it: two round
rims (outer 21 mm, inner 15 mm, 12 mm deep), recessed lenses, a bridge.

Boot (left foot): horizontal sections of the left foot piece and the left trouser leg; footprint hull + sole lip; the
foot part follows the foot's sliced hull + 7 mm; the shaft runs from the ankle hull to the top hull (the trouser leg at
the top, + 12 mm, so the hem goes inside), eased like the boot master (wide top, narrow above the ankle); top at TOP
(the masters' seam row 1118 of 00 -> 0.249 x 1.751 m); a rolled rim and an inner wall down to 0.385 closed by a hidden
disc. Weights: each vertex copies the nearest left foot / trouser vertex's weights, then two neighbour averaging passes.
Writes work/parts_v1.npz (vpos, tri, part: 10 helmet steel, 11 goggle rims and bridge, 12 lenses, 13 strap, 14 boot,
w dense over the base joints) and work/parts_v1.json. Usage: python3 build_parts.py"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import ConvexHull, cKDTree

C = Path(__file__).resolve().parents[1]
d = np.load(C / 'work' / 'base_lod0.npz')
pos, tri, comp, part = d['pos'], d['tri'], d['comp'], d['part']
jn = [str(n) for n in d['joint_names']]
J = {n: i for i, n in enumerate(jn)}
NA = 36
rep = {}
V, F, P, Wt = [], [], [], []


def add(verts, faces, p, weights):
    off = sum(len(v) for v in V)
    V.append(np.asarray(verts, float))
    F.append(np.asarray(faces, int) + off)
    P.append(np.full(len(faces), p))
    Wt.append(np.asarray(weights, float))


def slice_points(sel_faces, y):
    """Intersection points of the selected triangles' edges with the plane at height y (x, z)."""
    t = tri[sel_faces]
    out = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        pa, pb = pos[t[:, a]], pos[t[:, b]]
        s = (y - pa[:, 1]) / np.where(np.abs(pb[:, 1] - pa[:, 1]) < 1e-9, 1e-9, pb[:, 1] - pa[:, 1])
        ok = (s >= 0) & (s <= 1) & (np.abs(pb[:, 1] - pa[:, 1]) > 1e-9)
        p = pa[ok] + (pb[ok] - pa[ok]) * s[ok, None]
        out.append(p[:, [0, 2]])
    return np.concatenate(out) if out else np.zeros((0, 2))


def ring_faces(n, a0, b0, flip=False):
    f = []
    for k in range(n):
        k1 = (k + 1) % n
        q = [(a0 + k, a0 + k1, b0 + k1), (a0 + k, b0 + k1, b0 + k)]
        f += [(x[0], x[2], x[1]) for x in q] if flip else q
    return f


def fan(n, a0, c, flip=False):
    f = [(a0 + k, a0 + (k + 1) % n, c) for k in range(n)]
    return [(x[0], x[2], x[1]) for x in f] if flip else f


ang = np.linspace(0, 2 * np.pi, NA, endpoint=False)
dirs = np.stack([np.sin(ang), np.cos(ang)], 1)          # (x, z): angle 0 = front (+z)

# ------------------------------------------------------------------ helmet
head_f = np.nonzero((part == 1) & (comp == 1))[0]
skin_top = pos[np.unique(tri[head_f])][:, 1].max()
hc = np.array([-0.05, -0.05])                            # head axis (x, z) from the sections
hp = pos[np.unique(tri[head_f])]
hc = np.array([0.5 * (hp[hp[:, 1] > 1.66, 0].min() + hp[hp[:, 1] > 1.66, 0].max()),
               0.5 * (hp[hp[:, 1] > 1.66, 2].min() + hp[hp[:, 1] > 1.66, 2].max())])
BRIM_F, BRIM_S, BRIM_B, CAP = 1.664, 1.658, 1.643, 0.009
ys = np.arange(1.630, skin_top - 0.004, 0.006)
R = np.zeros((len(ys), NA))
for i, y in enumerate(ys):
    pts = slice_points(head_f, y) - hc
    ap = np.arctan2(pts[:, 0], pts[:, 1]) % (2 * np.pi)
    rp = np.linalg.norm(pts, axis=1)
    for k in range(NA):
        dd = np.abs((ap - ang[k] + np.pi) % (2 * np.pi) - np.pi)
        s = dd < np.pi / NA * 1.5
        R[i, k] = rp[s].max() if s.any() else np.nan
    R[i] = np.where(np.isnan(R[i]), np.nanmean(R[i]), R[i])
R = ndimage.gaussian_filter(R, (1.0, 1.2), mode=('nearest', 'wrap'))


def brim_y(a):
    f = np.cos(a)                                         # +1 front, -1 back
    return np.where(f > 0, BRIM_S + (BRIM_F - BRIM_S) * f, BRIM_S + (BRIM_S - BRIM_B) * f)


def radius(y, a):
    """Head radius at height y, azimuth a (interpolated), above the slices tapering to the crown."""
    k = (a % (2 * np.pi)) / (2 * np.pi) * NA
    k0 = int(np.floor(k)) % NA
    k1 = (k0 + 1) % NA
    t = k - np.floor(k)
    col = R[:, k0] * (1 - t) + R[:, k1] * t
    if y <= ys[-1]:
        return float(np.interp(y, ys, col))
    # above the last slice: ellipse-like close to the skull top
    top = skin_top
    r_last = col[-1]
    s = (y - ys[-1]) / (top - ys[-1])
    return float(r_last * np.sqrt(max(1 - s * s, 0)))


NR = 9
rings = []
for k, a in enumerate(ang):
    yb = float(brim_y(a))
    col = []
    for j in range(NR):
        s = j / NR
        # rings spaced by angle on a quarter ellipse from the brim to the crown
        th = s * np.pi / 2
        y = yb + (skin_top - yb) * np.sin(th)
        r = radius(y, a) + CAP
        col.append((hc[0] + dirs[k, 0] * r, y + CAP * np.sin(th), hc[1] + dirs[k, 1] * r))
    rings.append(col)
rings = np.array(rings)                                   # (NA, NR, 3)
hv = [rings[:, j] for j in range(NR)]
crown = np.array([hc[0], skin_top + CAP, hc[1]])
# brim: flange out, edge, underside back to the skin, inner ring
r0 = rings[:, 0]
out_dir = np.stack([dirs[:, 0], np.zeros(NA), dirs[:, 1]], 1)
flange = r0 + out_dir * 0.014 - np.array([0, 0.004, 0])
edge = flange - np.array([0, 0.004, 0])
under = r0 - out_dir * (CAP - 0.002) - np.array([0, 0.007, 0])
verts = np.concatenate(hv + [flange, edge, under, crown[None], np.array([[hc[0], brim_y(0) - 0.03, hc[1]]])])
nv_ring = NR + 3
faces = []
order = [j * NA for j in range(NR)] + [NR * NA, (NR + 1) * NA, (NR + 2) * NA]
# rings from 'under' (inside) -> edge -> flange -> dome up: build the strip in surface order
seq = [order[-1], order[-2], order[-3]] + order[:NR]
for a0, b0 in zip(seq[:-1], seq[1:]):
    faces += ring_faces(NA, a0, b0)
ci = (NR + 3) * NA
faces += fan(NA, order[NR - 1], ci)
faces += fan(NA, order[-1], ci + 1, flip=True)
hw = np.zeros((len(verts), len(jn)))
hw[:, J['B_Head']] = 1
add(verts, faces, 10, hw)
rep['helmet_brim_y'] = [BRIM_F, BRIM_S, BRIM_B]
rep['helmet_top_y'] = float(crown[1])
rep['helmet_brim_width_m'] = float(np.ptp(flange[:, 0]))
rep['head_axis_xz'] = hc.tolist()


def dome_point(a, y, extra=0.0):
    r = radius(y, a) + CAP + extra
    return np.array([hc[0] + np.sin(a) * r, y, hc[1] + np.cos(a) * r])


# strap band
yg = BRIM_F + 0.026
BAND = 0.009
band_out = [dome_point(a, yg + h, 0.004) for h in (-BAND, BAND) for a in ang]
band_in = [dome_point(a, yg + h, -0.003) for h in (-BAND, BAND) for a in ang]
bv = np.array(band_out + band_in)
f = ring_faces(NA, 0, NA) + ring_faces(NA, NA, 3 * NA) + ring_faces(NA, 3 * NA, 2 * NA) + ring_faces(NA, 2 * NA, 0)
bw = np.zeros((len(bv), len(jn)))
bw[:, J['B_Head']] = 1
add(bv, f, 13, bw)
# goggles: two rims and lenses on the front over the band
NS = 14
gsep = 0.034


def cylinder(c, n, r_out, r_in, depth, lens_recess):
    """Closed rim (outer wall, front annulus, inner wall, back annulus) and a recessed lens disc."""
    up = np.array([0, 1.0, 0])
    u = np.cross(up, n)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    t = np.linspace(0, 2 * np.pi, NS, endpoint=False)
    circ = lambda r: np.cos(t)[:, None] * u * r + np.sin(t)[:, None] * v * r
    back_o, front_o = c + circ(r_out), c + circ(r_out) + n * depth
    front_i, back_i = c + circ(r_in) + n * depth, c + circ(r_in) + n * 0.002
    rv = np.concatenate([back_o, front_o, front_i, back_i])
    rf = ring_faces(NS, 0, NS) + ring_faces(NS, NS, 2 * NS) + ring_faces(NS, 2 * NS, 3 * NS) + ring_faces(NS, 3 * NS, 0)
    lens = np.concatenate([c + circ(r_in * 1.02) + n * (depth - lens_recess), (c + n * (depth - lens_recess + 0.002))[None]])
    lf = fan(NS, 0, NS)
    return rv, rf, lens, lf


for sgn in (-1, 1):
    # azimuth of a point gsep to the side on the dome front
    a = sgn * gsep / (radius(yg, 0) + CAP)
    c = dome_point(a, yg, 0.004)
    n = c - np.array([hc[0], yg - 0.02, hc[1]])
    n /= np.linalg.norm(n)
    rv, rf, lv, lf = cylinder(c, n, 0.021, 0.015, 0.013, 0.004)
    gw = np.zeros((len(rv), len(jn)))
    gw[:, J['B_Head']] = 1
    add(rv, rf, 11, gw)
    lw = np.zeros((len(lv), len(jn)))
    lw[:, J['B_Head']] = 1
    add(lv, lf, 12, lw)
# bridge between the rims: a small box
cb = dome_point(0, yg, 0.010)
bx = np.array([[sx * 0.008, sy * 0.004, sz * 0.005] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) + cb
bf = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2),
      (1, 3, 7), (1, 7, 5)]
bxw = np.zeros((8, len(jn)))
bxw[:, J['B_Head']] = 1
add(bx, bf, 11, bxw)
rep['goggle_centre_y'] = yg

# ------------------------------------------------------------------ boot
XM = 0.5 * (d['rest'][J['B_L_UpperArm']][0, 3] + d['rest'][J['B_R_UpperArm']][0, 3])
foot_f = np.nonzero(comp == 14)[0]
leg_f = np.nonzero((comp == 4) & (pos[tri].mean(1)[:, 0] > XM + 0.01))[0]
TOP = 0.435
SOLE0 = 0.006                # sole bottom 6 mm up: the boot is longer than the foot and dips at heel and toe
src_f = np.concatenate([foot_f, leg_f])


def hull_ring(y, margin, sel=src_f, centre=None):
    pts = slice_points(sel, y)
    h = ConvexHull(pts)
    hp_ = pts[h.vertices]
    c = hp_.mean(0) if centre is None else centre
    a_p = np.arctan2(hp_[:, 0] - c[0], hp_[:, 1] - c[1])
    # radius of the hull polygon along each sample angle (ray-polygon)
    out = []
    poly = np.concatenate([hp_, hp_[:1]])
    for a in ang:
        dvec = np.array([np.sin(a), np.cos(a)])
        best = 0
        for p0, p1 in zip(poly[:-1], poly[1:]):
            e = p1 - p0
            M = np.array([dvec, -e]).T
            if abs(np.linalg.det(M)) < 1e-12:
                continue
            t_, s_ = np.linalg.solve(M, p0 - c)
            if t_ > 0 and 0 <= s_ <= 1:
                best = max(best, t_)
        out.append(best + margin)
    return c, np.array(out)


# levels: (y, margin, source y)
ankle_y, top_src = 0.13, 0.405
c_foot, r_foot = hull_ring(0.02, 0.0, sel=foot_f)
c_ank, r_ank = hull_ring(ankle_y, 0.010, sel=foot_f)
c_top, r_top = hull_ring(top_src, 0.013, sel=leg_f)
levels = []
for y, m in ((SOLE0, 0.010), (SOLE0 + 0.010, 0.012), (0.026, 0.008), (0.045, 0.008), (0.07, 0.008), (0.10, 0.008)):
    c, r = hull_ring(max(y, 0.02), m, sel=foot_f)
    levels.append((y, c, r))
levels.append((ankle_y, c_ank, r_ank))
for y in (0.18, 0.24, 0.30, 0.355, 0.395, TOP - 0.012):
    s = (y - ankle_y) / (top_src - ankle_y)
    e = (3 * s * s - 2 * s * s * s) ** 1.2
    levels.append((y, c_ank * (1 - e) + c_top * e, r_ank * (1 - e) + r_top * e))
levels.append((TOP, c_top, r_top + 0.004))              # rolled rim
bootv = []
for y, c, r in levels:
    bootv.append(np.stack([c[0] + dirs[:, 0] * r, np.full(NA, y), c[1] + dirs[:, 1] * r], 1))
# rim top and the inner wall
c, r = c_top, r_top
bootv.append(np.stack([c[0] + dirs[:, 0] * (r - 0.004), np.full(NA, TOP + 0.003), c[1] + dirs[:, 1] * (r - 0.004)], 1))
bootv.append(np.stack([c[0] + dirs[:, 0] * (r - 0.010), np.full(NA, TOP - 0.004), c[1] + dirs[:, 1] * (r - 0.010)], 1))
bootv.append(np.stack([c[0] + dirs[:, 0] * (r - 0.012), np.full(NA, 0.385), c[1] + dirs[:, 1] * (r - 0.012)], 1))
nl = len(bootv)
bv = np.concatenate(bootv + [np.array([[c_foot[0], SOLE0, c_foot[1]]]), np.array([[c[0], 0.385, c[1]]])])
f = []
for i in range(nl - 1):
    f += ring_faces(NA, i * NA, (i + 1) * NA)
f += fan(NA, 0, nl * NA, flip=True)                   # sole
f += fan(NA, (nl - 1) * NA, nl * NA + 1)              # hidden inner disc
# weights: nearest left foot / trouser vertex, then smoothing over the ring grid
lv = np.unique(tri[src_f])
kd = cKDTree(pos[lv])
_, idx = kd.query(bv)
W = np.zeros((len(bv), len(jn)))
for k, v in enumerate(lv[idx]):
    for j, x in zip(d['joints'][v], d['weights'][v]):
        W[k, j] += x
grid = W[:nl * NA].reshape(nl, NA, -1)
for _ in range(2):
    grid = 0.5 * grid + 0.125 * (np.roll(grid, 1, 1) + np.roll(grid, -1, 1)) + 0.125 * (
        np.concatenate([grid[:1], grid[:-1]]) + np.concatenate([grid[1:], grid[-1:]]))
W[:nl * NA] = grid.reshape(nl * NA, -1)
W /= W.sum(1, keepdims=True)
add(bv, f, 14, W)
rep['boot'] = {'top_y': TOP, 'sole_length_m': float(np.ptp(bootv[1][:, 2])), 'sole_width_m': float(np.ptp(bootv[1][:, 0])),
               'top_width_x_m': float(np.ptp(bootv[-4][:, 0])), 'top_depth_z_m': float(np.ptp(bootv[-4][:, 2])),
               'ankle_width_m': float(np.ptp(levels[6][2])), 'height_over_length': float(TOP / np.ptp(bootv[1][:, 2]))}
vpos = np.concatenate(V)
tri_ = np.concatenate(F)
part_ = np.concatenate(P)
w_ = np.concatenate(Wt)
np.savez_compressed(C / 'work' / 'parts_v1.npz', vpos=vpos, tri=tri_, part=part_, w=w_, joint_names=np.array(jn))
rep['tris'] = {str(p): int((part_ == p).sum()) for p in np.unique(part_)}
rep['tris_total'] = int(len(tri_))
json.dump(rep, open(C / 'work' / 'parts_v1.json', 'w'), indent=1, default=float)
print('PARTS', json.dumps(rep, default=float))
