"""Paint out the two dark squares Meshy left on the right wing's membrane beside a finger bone (front face around map
(1330, 285), back face around (275, 1315) on the 2048 wing map), by hand: a polygon per patch drawn round each square
from zoomed crops, cut back to the bone's edge line (the bone and its dark outline stay as painted), and filled with
membrane copied from further along the same bone (the same distance from the bone; colour matched to the membrane
ring round the patch), feathered 1.5 px. The same masks and copies apply to the normal and metal_rough maps (1024).
No roughness or colour selection: the masks are the polygons and the bone lines only.
Usage: wing_square_paint.py <in prefix> <out prefix> <overlay png> [check]
  (prefix: .../rob_ma_wings -> _basecolor.png, _normal.png, _metal_rough.png; check: only draw the masks)"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

src, dst, overlay = sys.argv[1:4]
check = len(sys.argv) > 4

# coordinates on the 2048 map
PATCHES = [
    # front face, right of the bone: the square's corners, cut at the bone's right edge line A
    {'poly': [(1321, 233), (1328, 236), (1368, 271), (1317, 340), (1294, 322)],
     'keep_side': ('A', +1), 'offset': [(-44, 101), (-35, 105), (-26, 109), (-17, 113)]},
    # front face, left of the bone: the lighter patch above the left outline B
    {'poly': [(1256, 220), (1271, 216), (1303, 211), (1270, 264), (1258, 270)],
     'keep_side': ('B', -1), 'offset': [(-44, 101), (-53, 97), (-62, 93), (-71, 89)]},
    # back face: the square round the bone, above and below its band (upper line U, lower line D)
    {'poly': [(223, 1264), (296, 1262), (323, 1299), (336, 1315), (276, 1370), (235, 1329), (210, 1297)],
     'keep_side': ('UD', 0), 'offset': [(113, -41), (113, -56), (113, -26), (128, -47)]},
    # back face, the pale square up and left of it (open membrane, no bone)
    {'poly': [(145, 1189), (215, 1189), (225, 1252), (192, 1262), (188, 1280), (140, 1280)],
     'keep_side': (None, 0), 'offset': [(80, -40), (100, -50), (60, -60)]},
    # the UV quads of the two membrane holes closed by fill_holes.py (work/sqp/hole_quads.json): the right wing's lay
    # on gutter smear, the left wing's on a dark mark
    {'poly': [(1192, 136), (1284, 140), (1260, 232), (1180, 220)],
     'keep_side': (None, 0), 'offset': [(0, -85), (-75, 0), (0, 95)]},
    {'poly': [(1545, 1540), (1625, 1543), (1633, 1558), (1590, 1582), (1548, 1584)],
     'keep_side': (None, 0), 'offset': [(0, -50), (0, 50), (30, -50)]},
]
LINES = {
    'A': [(1350, 190), (1325, 235), (1305, 297), (1291, 324), (1277, 357)],   # x as a function of y
    'B': [(1303, 211), (1268, 262)],
    'U': [(195, 1317), (355, 1254)],                                          # y as a function of x
    'D': [(195, 1349), (355, 1279)],
}
MARGIN = 1.5


def interp_x(pts, y):
    pts = sorted(pts, key=lambda p: p[1])
    return np.interp(y, [p[1] for p in pts], [p[0] for p in pts], left=None, right=None) if len(pts) > 1 else pts[0][0]


def line_x(name, y):
    pts = sorted(LINES[name], key=lambda p: p[1])
    ys, xs = np.array([p[1] for p in pts], float), np.array([p[0] for p in pts], float)
    # linear extrapolation beyond the ends
    k0 = (xs[1] - xs[0]) / (ys[1] - ys[0])
    k1 = (xs[-1] - xs[-2]) / (ys[-1] - ys[-2])
    out = np.interp(y, ys, xs)
    out = np.where(y < ys[0], xs[0] + (y - ys[0]) * k0, out)
    return np.where(y > ys[-1], xs[-1] + (y - ys[-1]) * k1, out)


def line_y(name, x):
    (x0, y0), (x1, y1) = LINES[name]
    return y0 + (x - x0) * (y1 - y0) / (x1 - x0)


def masks(size):
    f = size / 2048.0
    yy, xx = np.mgrid[0:size, 0:size].astype(float) / f
    out = []
    for p in PATCHES:
        im = Image.new('L', (size, size), 0)
        ImageDraw.Draw(im).polygon([(x * f, y * f) for x, y in p['poly']], fill=255)
        m = np.asarray(im) > 0
        side, sgn = p['keep_side']
        if side in ('A', 'B'):
            lx = line_x(side, yy)
            m &= (xx - lx) * sgn > MARGIN
        elif side == 'UD':
            m &= (yy < line_y('U', xx) - MARGIN) | (yy > line_y('D', xx) + MARGIN)
        out.append((m, [(int(round(ox * f)), int(round(oy * f))) for ox, oy in p['offset']]))
    return out


def shifted(img, dx, dy):
    """out[p] = img[p + (dx, dy)]"""
    return np.roll(np.roll(img, -dy, axis=0), -dx, axis=1)


def mean_on(a, sel, s):
    num = ndi.gaussian_filter(np.where(sel, a, 0.0), s)
    den = ndi.gaussian_filter(sel.astype(np.float64), s)
    return num / np.maximum(den, 1e-6)


def choose(bc, mk):
    """Per patch, the source offset per texel: the first offset (in order) whose source texel is membrane (not darker
    than 0.8 x the local membrane level round the patch), on the 2048 base colour."""
    luma = bc.astype(np.float64) @ [0.299, 0.587, 0.114]
    out = []
    for m, offs in mk:
        ring = ndi.binary_dilation(m, iterations=10) & ~ndi.binary_dilation(m, iterations=1)
        ring &= luma > 0.8 * np.median(luma[ring])
        level = mean_on(luma, ring, 8)
        pick = np.full(m.shape, -1, int)
        for k, (dx, dy) in enumerate(offs):
            ok = (shifted(luma, dx, dy) > 0.8 * level) & (pick < 0) & m
            pick[ok] = k
        pick[m & (pick < 0)] = 0
        out.append((m, offs, pick, ring))
    return out


def fill(img, plan, colour_match):
    """plan from choose() at 2048; img may be 1024 (masks and offsets scaled, picks taken by nearest texel)."""
    size = img.shape[0]
    f = size / 2048.0
    imgf = img.astype(np.float64)
    res = imgf.copy()
    for m2, offs2, pick2, ring2 in plan:
        if f != 1.0:
            m = np.asarray(Image.fromarray(m2.astype(np.uint8) * 255).resize((size, size), Image.BILINEAR)) > 127
            pick = pick2[::int(round(1 / f)), ::int(round(1 / f))].copy()
            pick[pick < 0] = 0          # texels of the resized mask whose 2048 pick fell outside it (were black)
            ring = ring2[::int(round(1 / f)), ::int(round(1 / f))]
            offs = [(int(round(dx * f)), int(round(dy * f))) for dx, dy in offs2]
        else:
            m, pick, ring, offs = m2, pick2, ring2, offs2
        srcimg = np.zeros_like(imgf)
        for k, (dx, dy) in enumerate(offs):
            sel = pick == k
            srcimg[sel] = shifted(imgf, dx, dy)[sel]
        if colour_match:
            # local brightness from the membrane ring round the patch; the fill keeps its own fine detail
            region = ndi.binary_dilation(m, iterations=4)
            den = ndi.gaussian_filter(ring.astype(np.float64), 10)
            for c in range(3):
                tgt = np.where(den > 0.02, mean_on(imgf[..., c], ring, 10), imgf[..., c][ring].mean())
                srcm = mean_on(srcimg[..., c], m, 10)
                srcimg[..., c] = np.where(region, srcimg[..., c] * tgt / np.maximum(srcm, 1), srcimg[..., c])
        a = np.clip(ndi.gaussian_filter(m.astype(np.float64), 1.5 * f) * 2.0, 0, 1)
        a = np.maximum(a, ndi.binary_erosion(m, iterations=1))
        a = np.where(m | ndi.binary_dilation(m, iterations=2), a, 0)
        a = np.where(m, np.maximum(a, 0.5), a)[..., None]
        res = res * (1 - a) + np.where(m[..., None], srcimg, res) * a
    return np.clip(res, 0, 255).astype(np.uint8)


bc = np.asarray(Image.open(src + '_basecolor.png').convert('RGB'))
mk = masks(bc.shape[0])
ov = bc.astype(np.float64).copy()
for m, _ in mk:
    ov[m] = ov[m] * 0.4 + np.array([0, 255, 0]) * 0.6
for name in 'AB':
    for y in range(180, 380):
        x = int(round(float(line_x(name, np.array(float(y))))))
        ov[y, x] = (255, 0, 0)
for name in 'UD':
    for x in range(150, 460):
        ov[int(round(line_y(name, x))), x] = (255, 0, 0)
crops = [ov[180:380, 1230:1400], ov[1170:1400, 120:380]]
h = max(c.shape[0] for c in crops)
sheet = np.full((h, sum(c.shape[1] for c in crops) + 10, 3), 255.0)
x = 0
for c in crops:
    sheet[:c.shape[0], x:x + c.shape[1]] = c
    x += c.shape[1] + 10
Image.fromarray(sheet.astype(np.uint8)).resize((sheet.shape[1] * 3, sheet.shape[0] * 3), Image.NEAREST).save(overlay)
if check:
    sys.exit(0)
plan = choose(bc, mk)
Image.fromarray(fill(bc, plan, True)).save(dst + '_basecolor.png')
for name in ('normal', 'metal_rough'):
    im = np.asarray(Image.open(src + f'_{name}.png').convert('RGB'))
    Image.fromarray(fill(im, plan, False)).save(dst + f'_{name}.png')
print('SOURCE PICKS', [np.bincount(p[m], minlength=len(o)).tolist() for m, o, p, _ in plan])
print('SQUARES PAINTED', [int(m.sum()) for m, _ in mk], 'texels on the 2048 map ->', dst)
