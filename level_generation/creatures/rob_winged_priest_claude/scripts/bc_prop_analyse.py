"""Tiers B and C back part from the prop masters (references_hd/prop_banner_crescent/, tier_c/): measurements and
textures, 0 credits. The coordinator's round-3 settlement: the crescent's embossed face (02_back.png, seen from the
priest's front) faces forward, the rods and the mounting block sit on its plain face (01_front.png, seen from behind);
the thin chains are cut; L5 hangs the banners from the rods and sizes the crescent to about 0.75 of the rod-tip span.

Masters: 01_front.png is the part seen from BEHIND the priest (image right = the priest's right, -X); 02_back.png
is seen from his FRONT (image right = +X).

1. Rods: a line fitted per rod to the rod pixels above the banners (rows 140-205), half width from the run widths;
   their crossing is the block centre.
2. Crescent: the plain face's bright pixels (rods and block removed, largest component); outer arc = lowest pixel per
   column, inner arc = highest pixel per column between the horn tips (block notch skipped); one axis-aligned
   ellipse fitted to each; the outline = inside the outer ellipse and outside the inner one (horn tips where they
   cross). The same outline serves both tiers (shared mesh); the fit is reported against each tier's mask.
3. Crescent texture per tier (2048 square): the embossed face (02_back, mirrored into the 01 frame) in the top-left
   1024 square, the plain face (01_front) in the top-right one, both cropped to the crescent's box; the rods and block
   painted on them are filled (harmonic fill from the surrounding crescent texels); a plain metal strip (the outer
   edge band's median, brushed) for the plate's chamfers and side, the rods and the rings; the block's own face
   (01_front) in a 256 square. Normal map from the relief (high-passed luminance), flat on the strip.
4. Banners per tier: each banner face rectified to a canonical 512 x 2048 map (u: inner edge -> outer edge, fitted
   lines; v: cloth top -> hem, per column), the rods, crescent and block painted over the cloth filled column-wise
   from below (the folds run vertically). Atlas columns: +X back face (01 image-left), +X front face (02
   image-right), -X back face (01 image-right), -X front face (02 image-left). The hem profile (tier C's scallops,
   +X back face) is written for the geometry.
Usage: python3 bc_prop_analyse.py <prop_banner_crescent dir> <out dir>"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage

SRC, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
TIERS = {'b': SRC, 'c': os.path.join(SRC, 'tier_c')}
LUMW = np.array([0.2126, 0.7152, 0.0722])


def load(path):
    return np.array(Image.open(path).convert('RGBA')).astype(np.float64) / 255


def save(img, path):
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)


rep = {}
# ---------------------------------------------------------------- 1. rods (tier B plain face)
P01 = load(os.path.join(SRC, '01_front.png'))
H, W = P01.shape[:2]
alpha = P01[..., 3] > 0.5
lum = P01[..., :3] @ LUMW
rods = []
for side, (xa, xb) in (('img_left', (120, 500)), ('img_right', (524, 904))):
    ys, xs, ws = [], [], []
    for y in range(140, 206):
        r = np.where(alpha[y, xa:xb] & (lum[y, xa:xb] > 0.35))[0]
        if len(r) < 8:
            continue
        runs = np.split(r, np.where(np.diff(r) > 1)[0] + 1)
        run = max(runs, key=len)
        ys.append(y); xs.append(xa + 0.5 * (run[0] + run[-1])); ws.append(len(run))
    m, q = np.polyfit(ys, xs, 1)
    rods.append({'m': float(m), 'q': float(q), 'half_width': float(np.median(ws)) / 2})
(m1, q1), (m2, q2) = [(r['m'], r['q']) for r in rods]
yc = (q2 - q1) / (m1 - m2)
xc = m1 * yc + q1
# rod tips: the top of the rod pixels near each line (the ring above them)
tips = []
for r in rods:
    for y in range(40, 200):
        x = r['m'] * y + r['q']
        xi = int(round(x))
        if alpha[y, max(xi - 6, 0):xi + 7].any():
            tips.append([float(x), float(y)])
            break
rep['rods'] = rods
rep['block_centre_px'] = [float(xc), float(yc)]
rep['rod_tips_px'] = tips
print('RODS', [(round(r['m'], 3), round(r['q'], 1), r['half_width']) for r in rods], 'cross', round(xc, 1),
      round(yc, 1), 'tips', tips)
yy, xx = np.mgrid[0:H, 0:W]


def rod_band(extra):
    band = np.zeros((H, W), bool)
    for r in rods:
        d = np.abs(xx - (r['m'] * yy + r['q'])) / np.sqrt(1 + r['m'] ** 2)
        band |= (d < r['half_width'] + extra) & (yy > 40) & (yy < yc + 10)
    return band


BLOCK_HALF = 40
block = (np.abs(xx - xc) < BLOCK_HALF) & (np.abs(yy - yc + 4) < BLOCK_HALF)
RB = rod_band(5) | block


# ---------------------------------------------------------------- 2. crescent outline
def crescent_mask(img):
    a = img[..., 3] > 0.5
    lm = img[..., :3] @ LUMW
    m = a & (lm > 0.30) & (xx > 270) & (xx < W - 270) & (yy > 360) & (yy < 760) & ~RB
    m = ndimage.binary_opening(m, iterations=3)
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    return lab == 1 + int(np.argmax(sizes))


def fit_ellipse(px, py, wts=None):
    # A x^2 + B x + C y^2 + D y = 1 (weighted rows)
    M = np.stack([px ** 2, px, py ** 2, py], 1)
    w = np.ones(len(px)) if wts is None else wts
    A, B, C, D = np.linalg.lstsq(M * w[:, None], w, rcond=None)[0]
    cx, cy = -B / (2 * A), -D / (2 * C)
    rhs = 1 + A * cx ** 2 + C * cy ** 2
    return float(cx), float(cy), float(np.sqrt(rhs / A)), float(np.sqrt(rhs / C))


cm = crescent_mask(P01)
cols = np.where(cm.any(0))[0]
low = np.array([np.where(cm[:, x])[0].max() for x in cols])
top = np.array([np.where(cm[:, x])[0].min() for x in cols])
left_tip = cols[np.argmin(np.where(cols < xc, top, 9999))]
right_tip = cols[np.argmin(np.where(cols > xc, top, 9999))]
# the horn tips lie on both ellipses (their crossing): heavily weighted points in both fits
TIPS = np.array([[left_tip, top[cols == left_tip][0]], [right_tip, top[cols == right_tip][0]]], float)
wo = np.concatenate([np.ones(len(cols)), [40.0, 40.0]])
E1 = fit_ellipse(np.concatenate([cols, TIPS[:, 0]]).astype(float), np.concatenate([low, TIPS[:, 1]]).astype(float), wo)
sel = (cols > left_tip + 25) & (cols < right_tip - 25) & (np.abs(cols - xc) > BLOCK_HALF + 30)
wi = np.concatenate([np.ones(int(sel.sum())), [40.0, 40.0]])
E2 = fit_ellipse(np.concatenate([cols[sel], TIPS[:, 0]]).astype(float),
                 np.concatenate([top[sel], TIPS[:, 1]]).astype(float), wi)
print('HORN TIPS', TIPS.tolist())
print('ELLIPSES outer', np.round(E1, 1), 'inner', np.round(E2, 1), 'horn tips x', left_tip, right_tip)


def ell(E, t):
    return E[0] + E[2] * np.cos(t), E[1] + E[3] * np.sin(t)


def inside(E, x, y):
    return ((x - E[0]) / E[2]) ** 2 + ((y - E[1]) / E[3]) ** 2 <= 1


# crossing points of the two ellipses: scan the outer one
t = np.linspace(0, 2 * np.pi, 20001)[:-1]
ex, ey = ell(E1, t)
ins = inside(E2, ex, ey)
flips = np.where(ins != np.roll(ins, 1))[0]
assert len(flips) == 2, flips
ta, tb = sorted(t[flips])
# keep the part of the outer ellipse outside the inner one (the lower arc: image y down, so sin > 0)
if inside(E2, *ell(E1, 0.5 * (ta + tb))):
    t_out = np.linspace(tb, ta + 2 * np.pi, 160)
else:
    t_out = np.linspace(ta, tb, 160)
ox, oy = ell(E1, t_out)
# inner arc between the same two points, the part inside the outer ellipse
ia = np.arctan2((oy[-1] - E2[1]) / E2[3], (ox[-1] - E2[0]) / E2[2])
ib = np.arctan2((oy[0] - E2[1]) / E2[3], (ox[0] - E2[0]) / E2[2])
cands = [np.linspace(ia, ib, 120), np.linspace(ia, ib + 2 * np.pi if ib < ia else ib - 2 * np.pi, 120)]
best = None
for c in cands:
    ixs, iys = ell(E2, c)
    score = np.mean(inside(E1, ixs, iys))
    if best is None or score > best[0]:
        best = (score, ixs, iys)
_, ixs, iys = best
outline = np.concatenate([np.stack([ox, oy], 1), np.stack([ixs, iys], 1)[1:-1]])


def poly_mask(poly):
    from PIL import ImageDraw
    im = Image.new('L', (W * 4, H * 4), 0)
    ImageDraw.Draw(im).polygon([(float(x) * 4, float(y) * 4) for x, y in poly], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) > 127


cres_poly = poly_mask(outline)
for tier, d in TIERS.items():
    m = crescent_mask(load(os.path.join(d, '01_front.png')))
    keep = ~RB
    iou = (m & cres_poly & keep).sum() / max(((m | cres_poly) & keep).sum(), 1)
    rep.setdefault('crescent_fit_iou', {})[tier] = float(iou)
    print('CRESCENT fit IoU', tier, round(float(iou), 4))
bx0, by0 = outline.min(0)
bx1, by1 = outline.max(0)
rep['crescent'] = {'outer': E1, 'inner': E2, 'outline_px': outline.round(2).tolist(),
                   'bbox_px': [float(bx0), float(by0), float(bx1), float(by1)]}
print('CRESCENT bbox', round(bx0, 1), round(by0, 1), round(bx1, 1), round(by1, 1), 'width px', round(bx1 - bx0, 1))


# ---------------------------------------------------------------- helpers: fills
def harmonic_fill(img, hole, valid, iters=400):
    """Fill hole texels from the valid ones around them (Jacobi iterations, coarse to fine start)."""
    o = img.copy()
    _, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)
    o[hole] = img[iy, ix][hole]
    k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], float) / 4
    for _ in range(iters):
        for c in range(o.shape[2]):
            sm = ndimage.convolve(o[..., c], k, mode='nearest')
            o[..., c][hole] = sm[hole]
    return o


def nearest_fill(img, valid):
    _, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)
    return img[iy, ix]


def column_fill(img, hole):
    """Each hole texel takes the nearest valid texel below it in its column (vertical folds), then a light blur
    across the filled region's edge."""
    o = img.copy()
    Hh = img.shape[0]
    for x in range(img.shape[1]):
        h = hole[:, x]
        if not h.any():
            continue
        valid = np.where(~h)[0]
        if not len(valid):
            continue
        rows = np.where(h)[0]
        below = np.searchsorted(valid, rows)
        src = np.where(below < len(valid), valid[np.minimum(below, len(valid) - 1)], valid[-1])
        o[rows, x] = img[src, x]
    soft = ndimage.binary_dilation(hole, iterations=3) & ~ndimage.binary_erosion(hole, iterations=3)
    blur = np.stack([ndimage.gaussian_filter(o[..., c], 1.5) for c in range(o.shape[2])], -1)
    o[soft] = blur[soft]
    return o


# ---------------------------------------------------------------- 3. crescent textures
CB = (int(np.floor(bx0)) - 6, int(np.floor(by0)) - 6, int(np.ceil(bx1)) + 6, int(np.ceil(by1)) + 6)
cw, ch = CB[2] - CB[0], CB[3] - CB[1]
CS = 1016 / max(cw, ch)
STRIP = {'x0': 1060, 'x1': 2040, 'y0': 1060, 'y1': 1180}       # plain metal (u along, v across)
BLOCKTEX = {'x0': 16, 'y0': 1060, 'size': 240}
rep['crescent_tex'] = {'crop': CB, 'scale': CS, 'front_origin': [4, 4], 'back_origin': [1028, 4], 'strip': STRIP,
                       'block': BLOCKTEX}
mirror_ok = {}
for tier, d in TIERS.items():
    f01 = load(os.path.join(d, '01_front.png'))
    f02 = load(os.path.join(d, '02_back.png'))[:, ::-1]                # into the 01 frame (mirrored)
    sh = int(round(2 * xc - (W - 1))) if False else 0
    m01 = crescent_mask(f01)
    m02 = crescent_mask(f02)
    mirror_ok[tier] = float((m01 & m02).sum() / max((m01 | m02).sum(), 1))
    hole = (RB | rod_band(8)) & cres_poly
    hole02 = (RB | rod_band(8)) & cres_poly            # rods/block drawn on the embossed view too (mirror-symmetric)
    valid01 = cres_poly & ~hole & (f01[..., 3] > 0.5)
    valid02 = cres_poly & ~hole02 & (f02[..., 3] > 0.5)
    face01 = harmonic_fill(f01[..., :3], hole, valid01)
    face02 = harmonic_fill(f02[..., :3], hole02, valid02)
    face01 = nearest_fill(face01, cres_poly)
    face02 = nearest_fill(face02, cres_poly)
    tex = np.zeros((2048, 2048, 3))

    def put(img, ox, oy):
        c = Image.fromarray((np.clip(img[CB[1]:CB[3], CB[0]:CB[2]], 0, 1) * 255 + 0.5).astype(np.uint8))
        c = np.array(c.resize((int(round(cw * CS)), int(round(ch * CS))), Image.LANCZOS)).astype(np.float64) / 255
        tex[oy:oy + c.shape[0], ox:ox + c.shape[1]] = c
        return c.shape

    shp = put(face02, 4, 4)
    put(face01, 1028, 4)
    band = cres_poly & ~ndimage.binary_erosion(cres_poly, iterations=8)
    edge = np.median(f01[..., :3][band & (f01[..., 3] > 0.5) & ~hole], axis=0)
    rep.setdefault('metal_rgb', {})[tier] = (edge * 255).round(1).tolist()
    rng = np.random.default_rng(11)
    n = STRIP['x1'] - STRIP['x0']
    brush = ndimage.gaussian_filter1d(rng.normal(0, 1, n), 5)
    brush = 1.0 + 0.03 * brush / max(np.abs(brush).max(), 1e-9)
    across = np.linspace(0, 1, STRIP['y1'] - STRIP['y0'])
    shade = 1.0 + 0.06 * np.cos(np.pi * (across - 0.5))
    tex[STRIP['y0']:STRIP['y1'], STRIP['x0']:STRIP['x1']] = np.clip(
        edge[None, None, :] * shade[:, None, None] * brush[None, :, None], 0, 1)
    bs = BLOCK_HALF - 4
    bcrop = f01[int(yc - 4 - bs):int(yc - 4 + bs), int(xc - bs):int(xc + bs), :3]
    bimg = np.array(Image.fromarray((np.clip(bcrop, 0, 1) * 255 + 0.5).astype(np.uint8)).resize(
        (BLOCKTEX['size'], BLOCKTEX['size']), Image.LANCZOS)).astype(np.float64) / 255
    tex[BLOCKTEX['y0']:BLOCKTEX['y0'] + BLOCKTEX['size'], BLOCKTEX['x0']:BLOCKTEX['x0'] + BLOCKTEX['size']] = bimg
    used = np.zeros((2048, 2048), bool)
    used[4:4 + shp[0], 4:4 + shp[1]] = True
    used[4:4 + shp[0], 1028:1028 + shp[1]] = True
    used[STRIP['y0']:STRIP['y1'], STRIP['x0']:STRIP['x1']] = True
    used[BLOCKTEX['y0']:BLOCKTEX['y0'] + BLOCKTEX['size'], BLOCKTEX['x0']:BLOCKTEX['x0'] + BLOCKTEX['size']] = True
    tex = nearest_fill(tex, used)
    save(tex, os.path.join(OUT, f'crescent_{tier}_basecolor.png'))
    lm = tex @ LUMW
    height = ndimage.gaussian_filter(lm, 1.2) - ndimage.gaussian_filter(lm, 10)
    gx = ndimage.sobel(height, 1) / 8; gy = ndimage.sobel(height, 0) / 8
    nrm = np.stack([-6.0 * gx, 6.0 * gy, np.ones_like(gx)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    nrm[STRIP['y0'] - 8:STRIP['y1'] + 8, STRIP['x0'] - 8:STRIP['x1'] + 8] = (0, 0, 1)
    Image.fromarray(((nrm * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(
        os.path.join(OUT, f'crescent_{tier}_normal.png'))
rep['crescent_mirror_iou'] = mirror_ok
print('MIRROR IoU (02 mirrored vs 01)', mirror_ok, 'metal', rep['metal_rgb'])

# ---------------------------------------------------------------- 4. banners
CW, CHH = 512, 2048
cres_occl = ndimage.binary_dilation(cres_poly, iterations=6) | rod_band(8) | block


def banner_canon(img, side, mirrored):
    """side: 'img_left' / 'img_right' banner of the image; returns (canonical RGB, info). The inner edge is the one
    toward the image centre."""
    a = img[..., 3] > 0.5
    occl = cres_occl[:, ::-1] if mirrored else cres_occl
    xs_all = np.arange(W)
    half = xs_all < W / 2 if side == 'img_left' else xs_all >= W / 2
    cloth = a & half[None, :]
    # top of the cloth: first opaque row per column, outer half of the banner (chains cut above it)
    body = cloth & ~occl & (yy > 120)            # below the rod rings and the cut chains
    rows_first = np.array([np.argmax(body[:, x]) if body[:, x].any() else H for x in range(W)])
    cols = np.where(half & (rows_first < H))[0]
    # outer edge / inner edge lines from rows clear of the crescent and the tassels
    ys = np.arange(800, 1380, 4)
    outer, inner = [], []
    for y in ys:
        r = np.where(cloth[y] & ~occl[y])[0]
        if not len(r):
            continue
        runs = np.split(r, np.where(np.diff(r) > 1)[0] + 1)
        run = runs[0] if side == 'img_left' else runs[-1]          # the banner, not a stray
        if side == 'img_left':
            outer.append((y, run[0])); inner.append((y, run[-1]))
        else:
            outer.append((y, run[-1])); inner.append((y, run[0]))
    o_m, o_q = np.polyfit(*np.array(outer, float).T, 1)
    i_m, i_q = np.polyfit(*np.array(inner, float).T, 1)
    # the cloth's top edge descends toward the inner edge (it hangs along the rod): a line y = t_m x + t_q fitted
    # (trimmed) to the first cloth row of the columns in the outer 75 % of the banner width
    xo6, xi6 = o_m * 600 + o_q, i_m * 600 + i_q
    frac = (cols - xo6) / (xi6 - xo6)
    tc = cols[(frac > 0.04) & (frac < 0.75)]
    ty = rows_first[tc].astype(float)
    keep = np.ones(len(tc), bool)
    for _ in range(4):
        t_m, t_q = np.polyfit(tc[keep].astype(float), ty[keep], 1)
        res = np.abs(ty - (t_m * tc + t_q))
        keep = res < max(6.0, np.percentile(res[keep], 80))
    # hem per column: last opaque row
    hem = np.array([np.where(cloth[:, x])[0].max() if cloth[:, x].any() else 0 for x in range(W)], float)
    hole = occl & ~(a & ~half[None, :])
    filled = column_fill(img[..., :3], hole | ~a)
    # canonical sampling: a across (inner 0 -> outer 1, at the sampled row), b down (top line -> hem, per column)
    A = (np.arange(CW) + 0.5) / CW
    B = (np.arange(CHH) + 0.5) / CHH
    AA, BB = np.meshgrid(A, B)
    hem_s = ndimage.uniform_filter1d(hem, 3)
    yh = np.median(hem_s[cols])
    yb = 400 + BB * (yh - 400)
    for _ in range(4):
        xi = i_m * yb + i_q
        xo = o_m * yb + o_q
        x = xi + AA * (xo - xi)
        hx = np.interp(x, np.arange(W), hem_s)
        tx = t_m * x + t_q
        yb = tx + BB * (hx - tx)
    out = np.stack([ndimage.map_coordinates(filled[..., c], [yb, x], order=1, mode='nearest') for c in range(3)], -1)
    # hem profile in canonical units: hem(a) - mean hem, as a fraction of that column's length
    ah = (np.arange(65)) / 64
    xh = (i_m * yh + i_q) + ah * ((o_m * yh + o_q) - (i_m * yh + i_q))
    top_h = t_m * xh + t_q
    prof = (np.interp(xh, np.arange(W), hem_s) - yh) / (yh - top_h)
    xin_top = (i_q + i_m * t_q) / (1 - i_m * t_m)            # inner edge line meets the top line
    xout_top = (o_q + o_m * t_q) / (1 - o_m * t_m)
    info = {'top_line': [float(t_m), float(t_q)], 'outer_line': [float(o_m), float(o_q)],
            'inner_line': [float(i_m), float(i_q)], 'hem_median': float(yh),
            'top_inner_px': [float(xin_top), float(t_m * xin_top + t_q)],
            'top_outer_px': [float(xout_top), float(t_m * xout_top + t_q)],
            'width_hem_px': float(abs((o_m - i_m) * yh + o_q - i_q)),
            'hem_profile': prof.round(4).tolist()}
    return out, info


for tier, d in TIERS.items():
    f01 = load(os.path.join(d, '01_front.png'))
    f02 = load(os.path.join(d, '02_back.png'))
    atlas = np.zeros((CHH, 4 * CW, 3))
    infos = {}
    # +X banner: 01 image-left (back face), 02 image-right (front face); -X: 01 image-right, 02 image-left
    for col, (name, img, side, mir) in enumerate((('px_back', f01, 'img_left', False),
                                                   ('px_front', f02, 'img_right', True),
                                                   ('nx_back', f01, 'img_right', False),
                                                   ('nx_front', f02, 'img_left', True))):
        canon, info = banner_canon(img, side, mir)
        atlas[:, col * CW:(col + 1) * CW] = canon
        infos[name] = info
        print('BANNER', tier, name, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in info.items()
                                     if k != 'hem_profile'})
    save(atlas, os.path.join(OUT, f'banner_{tier}_basecolor.png'))
    rep.setdefault('banners', {})[tier] = infos
json.dump(rep, open(os.path.join(OUT, 'prop.json'), 'w'), indent=1)
print('WROTE', OUT)
