"""Plague Zombie pickaxe (brief decision 6), built from references_hd/prop_pickaxe/01_face.png (1024x1536 RGBA, the
alpha is the silhouette; haft vertical, butt down, broad blade left, short spike right). The image is both the shape
and the texture, as rob_soldier_claude/scripts/build_glaive.py:
  - haft and its top knob: a turned solid from the alpha's half-width about the haft axis per row (the haft runs up
    through the collar, hidden there, to the knob above it); UVs at the silhouette column of each side vertex, so the
    front and the back show the painted wood;
  - head (collar, blade, spike): the alpha outline above the collar's lower edge (the knob cut out), simplified, a
    flat lens: knife edge on the outline, rising to a flat half-thickness (blade and spike HALF_T, the collar
    HALF_COLLAR) with slopes BEVEL; every vertex UV at its own image position (front and back the same pixels);
  - texture: the image cropped to the silhouette box, background filled from the nearest painted texel, 512x1024.
Frame (attachment, the Sword_R joint): the haft on +Y, head up (+Y), the butt at -GRIP (the grip point at the origin),
blade toward +X (ROLL turns it about Y), thickness along Z. Length LENGTH (Maestro's frames: about 0.9 m against the
1.75 m body; side view 230 px of 445).
LODs: four meshes, the first with extras.openyamm_lods [1, 2, 3].
Usage: build_pickaxe.py <out.glb> <report.json> [roll_deg] [tilt axis x,y,z,deg (socket frame, after the roll)]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import Delaunay

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbw  # noqa: E402

C = Path(__file__).resolve().parents[1]
SRC = C.parent / 'references_hd' / 'prop_pickaxe' / '01_face.png'
OUT, REPORT = sys.argv[1], sys.argv[2]
ROLL = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
TILT = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [1.0, 0, 0, 0.0]   # axis x,y,z, deg
LENGTH, GRIP = 0.86, 0.10
HALF_T, HALF_COLLAR, BEVEL = 0.006, 0.024, 0.30
COLLAR_X = (470, 585)

LODS = [dict(tol=2.5, sides=8, grid=34, rows=12), dict(tol=4.5, sides=6, grid=60, rows=8),
        dict(tol=8.0, sides=5, grid=110, rows=5), dict(tol=14.0, sides=4, grid=400, rows=3)]

im = np.asarray(Image.open(SRC).convert('RGBA'))
fg = im[..., 3] > 128
fg = ndimage.binary_fill_holes(ndimage.binary_opening(fg, np.ones((3, 3))))
H, W = fg.shape
ys = np.nonzero(fg.any(1))[0]
Y0, Y1 = int(ys.min()), int(ys.max())                   # knob top .. butt
SC = LENGTH / (Y1 - Y0)                                  # m per px
# haft centre line and half widths (rows below the head)
rows = np.arange(Y0, Y1 + 1)
band = np.zeros(W, bool)
band[470:575] = True
hx = []
for y in rows:
    c = np.nonzero(fg[y] & band)[0]
    hx.append((c.min(), c.max()) if len(c) else (np.nan, np.nan))
hx = np.array(hx, float)
low = rows > 320
cx = float(np.nanmedian((hx[low, 0] + hx[low, 1]) / 2))
# head rows: where the silhouette is wider than the haft band
wide = np.array([fg[y].sum() for y in rows]) > 1.6 * np.nanmedian(hx[low, 1] - hx[low, 0] + 1)
head_rows = rows[wide]
HEAD_Y0, HEAD_Y1 = int(head_rows.min()), int(head_rows.max())
rad = (hx[:, 1] - hx[:, 0] + 1) / 2
r_haft = float(np.nanmedian(rad[low]))
KT = int(np.nonzero(fg[:, int(round(cx))])[0].min())     # knob top
KB = KT + 50                                              # knob piece ends inside the collar
HA = HEAD_Y1 - 14                                         # lower haft starts inside the collar
rad = ndimage.median_filter(np.nan_to_num(rad, nan=r_haft), 9)
r_knob = float(np.median(rad[KT - Y0 + 4:KT - Y0 + 24]))
rad[KT - Y0 + 24:HEAD_Y1 - Y0 + 1] = np.minimum(rad[KT - Y0 + 24:HEAD_Y1 - Y0 + 1], r_knob)   # inside the collar
rad[HA - Y0:HEAD_Y1 - Y0 + 1] = r_haft
# texture atlas (1024x512 canvas at the image's own scale): the head's box top left; the haft and the knob unrolled
# (circumference CIRC x 2 pi r_haft px across a strip, resampled from the front view) in strips right of and below it
AW, AH, CIRC = 1024, 512, 1.15
HBX0, HBY0 = int(np.nonzero(fg.any(0))[0].min()) - 3, Y0 - 3
HBW, HBH = int(np.nonzero(fg.any(0))[0].max()) + 4 - HBX0, HEAD_Y1 + 4 - HBY0


def to_uv(px, py):
    """head pixels -> canvas UV (the head box copied at (2, 2))."""
    return np.stack([(px - HBX0 + 2) / AW, (py - HBY0 + 2) / AH], -1)


def to_model(px, py, z):
    """image px -> model (blade toward +X before ROLL: the blade is image-left)."""
    x = -(px - cx) * SC
    y = (Y1 - py) * SC - GRIP
    return np.stack([x, y, z], -1)


SHT = int(round(CIRC * 2 * np.pi * r_haft))
STRIPS = [(HBW + 6, 2, AW - HBW - 8), (2, HBH + 6, AW - 4)]   # (x0, y0, length) in canvas px
assert HBH + 6 + SHT <= AH and SHT + 2 <= HBH + 4, (HBH, SHT)
SEGS = [(HA, Y1), (KT, KB)]                                   # haft source rows in strip order


def strip_place(s):
    """haft coordinate s (px along the strips) -> (strip index, canvas x)."""
    acc = 0
    for k, (x0, y0, ln) in enumerate(STRIPS):
        if s <= acc + ln:
            return k, x0 + (s - acc)
        acc += ln
    raise ValueError('haft longer than the strips')


def haft_mesh(sides, nrows):
    """Lower haft (open top inside the collar, capped butt) and knob (capped top, open bottom inside the collar)."""
    P, U, N, F = [], [], [], []
    s_base = 0
    th = np.linspace(0, 2 * np.pi, sides + 1)
    for si, (ya, yb) in enumerate(SEGS):
        n_r = nrows if si == 0 else 3
        ys_ = list(np.linspace(ya, yb, n_r).round().astype(int))
        # strip boundaries crossed: add the rows there (duplicated rings, one per strip)
        acc = 0
        for x0, y0, ln in STRIPS:
            acc += ln
            yy = ya + acc - s_base
            if ya < yy < yb:
                ys_.append(int(yy))
        ys_ = sorted(set(ys_))
        rings = []
        for i, y in enumerate(ys_):
            s = s_base + (y - ya)
            ks = sorted({strip_place(max(s - 1e-6, 0))[0], strip_place(s + 1e-6)[0]})
            ring = {}
            for k in ks:
                x0, y0, ln = STRIPS[k]
                acc_k = sum(L_[2] for L_ in STRIPS[:k])
                cxp = x0 + (s - acc_k)
                r = rad[y - Y0]
                base = len(P)
                for t in th:
                    P.append(to_model(cx + r * np.sin(t), y, r * np.cos(t) * SC))
                    N.append((-np.sin(t), 0, np.cos(t)))
                    U.append(((cxp + 0.5) / AW, (y0 + t / (2 * np.pi) * SHT) / AH))
                ring[k] = base
            rings.append((y, s, ring))
        for (ya_, sa, ra), (yb_, sb, rb) in zip(rings[:-1], rings[1:]):
            k = strip_place((sa + sb) / 2)[0]
            a0, b0 = ra[k], rb[k]
            for j in range(sides):
                a, b, c, d = a0 + j, a0 + j + 1, b0 + j, b0 + j + 1
                F += [(a, b, c), (b, d, c)]
        # cap: butt (lower haft) / top (knob)
        y_cap, (_, s_c, rc) = (ys_[-1], rings[-1]) if si == 0 else (ys_[0], rings[0])
        k = list(rc)[0]
        c0 = len(P)
        P.append(to_model(cx, y_cap + (1 if si == 0 else -1), 0))
        N.append((0, -1 if si == 0 else 1, 0))
        U.append(U[rc[k] + sides // 2])
        for j in range(sides):
            a, b = rc[k] + j, rc[k] + j + 1
            F.append((a, b, c0) if si == 0 else (b, a, c0))
        s_base += (yb - ya) + 6
    return np.array(P), np.array(U), np.array(N, float), np.array(F)


def haft_texture():
    """Canvas strips: per strip column the source row, per strip row the angle; bilinear from the front view."""
    can = np.zeros((AH, AW, 3), np.float32)
    msk = np.zeros((AH, AW), bool)
    src = im[..., :3].astype(np.float32)
    s_base = 0
    for ya, yb in SEGS:
        for y in range(ya, yb + 1):
            k, xc = strip_place(s_base + (y - ya))
            x0, y0, ln = STRIPS[k]
            t = (np.arange(SHT) + 0.5) / SHT * 2 * np.pi
            r = rad[y - Y0] - 1.0
            sx = cx + r * np.sin(t)
            x_i = np.clip(np.floor(sx).astype(int), 0, W - 2)
            fx = (sx - x_i)[:, None]
            col = src[y, x_i] * (1 - fx) + src[y, x_i + 1] * fx
            can[y0:y0 + SHT, int(xc)] = col
            msk[y0:y0 + SHT, int(xc)] = True
        s_base += (yb - ya) + 6
    return can, msk


def outline(mask, tol):
    """Outer boundary of the mask as a simplified polygon (Douglas-Peucker), px coordinates (x, y)."""
    lab, n = ndimage.label(mask)
    mask = lab == (1 + np.argmax(ndimage.sum(mask, lab, range(1, n + 1))))
    # Moore neighbour tracing from the top-left pixel
    ys_, xs_ = np.nonzero(mask)
    s = (int(ys_.min()), int(xs_[ys_ == ys_.min()].min()))
    nbr = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    path, cur, back = [s], s, 6
    for _ in range(200000):
        for k in range(8):
            d = (back + 1 + k) % 8
            q = (cur[0] + nbr[d][0], cur[1] + nbr[d][1])
            if 0 <= q[0] < mask.shape[0] and 0 <= q[1] < mask.shape[1] and mask[q]:
                back = (d + 4) % 8
                cur = q
                break
        if cur == s:
            break
        path.append(cur)
    c = np.array(path, float)[:, ::-1] + 0.5          # (x, y) pixel centres

    def dp(a, b):
        seg = c[a:b + 1]
        if b - a < 2:
            return [a]
        p0, p1 = c[a], c[b]
        e = p1 - p0
        ln = np.linalg.norm(e)
        dd = np.abs((e[0] * (seg[:, 1] - p0[1]) - e[1] * (seg[:, 0] - p0[0]))) / ln if ln > 1e-9 else np.linalg.norm(seg - p0, axis=1)
        k = int(np.argmax(dd))
        if dd[k] > tol:
            return dp(a, a + k) + dp(a + k, b)
        return [a]
    sys.setrecursionlimit(100000)
    far = int(np.argmax(np.linalg.norm(c - c[0], axis=1)))
    idx = dp(0, far) + dp(far, len(c) - 1)
    return c[idx]


def head_mesh(tol, grid):
    m = fg.copy()
    m[HEAD_Y1 + 1:] = False
    m[:HEAD_Y0] = False
    poly = outline(m, tol)
    # interior points
    gy, gx = np.mgrid[HEAD_Y0:HEAD_Y1:grid, 205:820:grid]
    gp = np.stack([gx.ravel(), gy.ravel()], 1)
    dist = ndimage.distance_transform_edt(m)
    inside = dist[gp[:, 1].astype(int), gp[:, 0].astype(int)] > grid / 2
    gp = gp[inside]
    pts = np.concatenate([poly, gp])
    tri = Delaunay(pts).simplices
    cen = pts[tri].mean(1)
    keep = m[np.clip(cen[:, 1].astype(int), 0, H - 1), np.clip(cen[:, 0].astype(int), 0, W - 1)]
    tri = tri[keep]
    d_m = dist[np.clip(pts[:, 1].astype(int), 0, H - 1), np.clip(pts[:, 0].astype(int), 0, W - 1)] * SC
    d_m[:len(poly)] = 0
    collar = (pts[:, 0] >= COLLAR_X[0]) & (pts[:, 0] <= COLLAR_X[1])
    hmax = np.where(collar, HALF_COLLAR, HALF_T)
    slope = np.where(collar, 1.2, BEVEL)
    h = np.minimum(hmax, 0.0008 + d_m * slope)
    h[:len(poly)] = 0.0008
    n = len(pts)
    P = np.concatenate([to_model(pts[:, 0], pts[:, 1], h), to_model(pts[:, 0], pts[:, 1], -h)])
    U = np.concatenate([to_uv(pts[:, 0], pts[:, 1])] * 2)
    # orientation: front (+z) faces wind counter-clockwise seen from +z
    a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    flip = np.cross(b - a, c - a)[:, 2] < 0
    tri[flip] = tri[flip][:, ::-1]
    F = list(tri) + list(tri[:, ::-1] + n)
    # rim: quads between the front and back outline (outline points are 0..len(poly)-1)
    k = len(poly)
    # outline direction vs front winding: make the rim face outward
    for i in range(k):
        j = (i + 1) % k
        F += [(i, j, j + n), (i, j + n, i + n)]
    F = np.array(F)
    # fix rim winding by the outward test on the first rim quad
    rim0 = len(F) - 2 * k
    a, b, c = P[F[rim0, 0]], P[F[rim0, 1]], P[F[rim0, 2]]
    nrm = np.cross(b - a, c - a)
    cen0 = P[:n].mean(0)
    if nrm @ ((a + b) / 2 - cen0) < 0:
        F[rim0:] = F[rim0:, ::-1]
    return P, U, F


def roll(P):
    t = np.radians(ROLL)
    R = np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])
    ax = np.array(TILT[:3]) / max(np.linalg.norm(TILT[:3]), 1e-12)
    a = np.radians(TILT[3])
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    Rt = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
    return P @ (Rt @ R).T


# texture: head box (both faces use the same pixels), haft strips, background filled from the nearest painted texel
can, msk = haft_texture()
hb = im[HBY0:HBY0 + HBH, HBX0:HBX0 + HBW].astype(np.float32)
hm = fg[HBY0:HBY0 + HBH, HBX0:HBX0 + HBW].copy()
hm[KB - HBY0:] &= True
can[2:2 + HBH, 2:2 + HBW] = np.where(hm[..., None], hb[..., :3], can[2:2 + HBH, 2:2 + HBW])
msk[2:2 + HBH, 2:2 + HBW] |= hm
_, (iy, ix) = ndimage.distance_transform_edt(~msk, return_indices=True)
tex = Image.fromarray(can[iy, ix].clip(0, 255).astype(np.uint8))
# metallic-roughness: R specular mask (steel 0.55, wood 0.12), G roughness (steel 150, wood 220)
steel = np.zeros((AH, AW), bool)
steel[2:2 + HBH, 2:2 + HBW] = hm
mr = np.zeros((AH, AW, 3), np.uint8)
mr[..., 0] = np.where(steel, 140, 30)
mr[..., 1] = np.where(steel, 150, 220)
# the knob and the haft rows inside the head box are wood: the head box holds the collar and blade only (steel)
mr_im = Image.fromarray(mr)
prims, rep = [], {'tilt': TILT, 'length_m': LENGTH, 'grip_from_butt_m': GRIP, 'haft_radius_m': r_haft * SC, 'roll_deg': ROLL,
                  'm_per_px': SC, 'head_rows_px': [HEAD_Y0, HEAD_Y1], 'knob_rows_px': [KT, KB], 'strip_px': SHT,
                  'lods': []}
for li, L in enumerate(LODS):
    hp, hu, hn, hf = haft_mesh(L['sides'], L['rows'])
    dp, du, df = head_mesh(L['tol'], L['grid'])
    fn = np.cross(dp[df[:, 1]] - dp[df[:, 0]], dp[df[:, 2]] - dp[df[:, 0]])
    dn = np.zeros_like(dp)
    for k in range(3):
        np.add.at(dn, df[:, k], fn)
    P = roll(np.concatenate([hp, dp]))
    N = roll(np.concatenate([hn, dn]))
    U = np.concatenate([hu, du])
    Fc = np.concatenate([hf, df + len(hp)])
    prims.append(dict(name='Pickaxe' if li == 0 else f'Pickaxe_LOD{li}', pos=P, nrm=N, uv=U, tri=Fc,
                      image=tex if li == 0 else None))
    rep['lods'].append(int(len(Fc)))
    if li == 0:
        rep['bounds'] = [P.min(0).round(4).tolist(), P.max(0).round(4).tolist()]
tex.save(Path(OUT).with_suffix('.basecolor.png'))
glbw.write_lods(OUT, prims, material='Pickaxe', extras_lods=[1, 2, 3], mr_image=mr_im,
                mat_extras={'openyamm_specular': 1, 'openyamm_specular_mask': True})
json.dump(rep, open(REPORT, 'w'), indent=1, default=float)
print('PICKAXE', json.dumps(rep, default=float))
