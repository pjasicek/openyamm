"""Tier C neck unwrapped around the neck axis (azimuth vs height): part 1 faces tan, part 21 pink (outer > R_SPLIT from
the axis dark pink), part 22 cyan, part 1's open boundary yellow; drawn nearest-outward (largest radius wins).
Args: <npz> <out png>"""
import sys
import numpy as np
from collections import defaultdict
from PIL import Image, ImageDraw

d = np.load(sys.argv[1]); co, tri, lab = d['co'], d['tri'], d['lab']
fl = lab[tri[:, 0]]
band = co[np.unique(tri[fl == 1])]; band = band[(band[:, 2] > 0.74) & (band[:, 2] < 0.78)]
band = band[np.abs(band[:, 0]) < 0.12]
C = band[:, :2].mean(0)
print('neck axis', C.round(4))
cen = co[tri].mean(1)
keep = np.isin(fl, [1, 21, 22]) & (cen[:, 2] > 0.6) & (cen[:, 2] < 0.95) & (np.linalg.norm(cen[:, :2] - C, axis=1) < 0.16)
W, H = 1440, 700
z0, z1 = 0.6, 0.95
img = np.full((H, W, 3), 50.0); rb = np.full((H, W), -1.0)


def uv(p):
    a = np.degrees(np.arctan2(p[..., 0] - C[0], p[..., 1] - C[1]))      # 0 = back (+Y), +-180 front
    return (a + 180) / 360 * W, (z1 - p[..., 2]) / (z1 - z0) * H


for i in np.where(keep)[0]:
    P = co[tri[i]]
    x, y = uv(P)
    if x.max() - x.min() > W / 2: continue
    r = np.linalg.norm(P[:, :2] - C, axis=1).mean()
    col = {1: (225, 175, 135), 21: (220, 120, 200) if r < 0.085 else (150, 60, 130), 22: (110, 210, 215)}[fl[i]]
    x0, x1, y0, y1 = int(x.min()), int(x.max()) + 1, int(y.min()), int(y.max()) + 1
    gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
    (ax, ay), (bx, by), (cx, cy) = zip(x, y)
    dd = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(dd) < 1e-9: continue
    w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / dd
    w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / dd
    m = (w0 >= 0) & (w1 >= 0) & (1 - w0 - w1 >= 0)
    gx, gy = gx[m].astype(int), gy[m].astype(int)
    ok = (gx >= 0) & (gx < W) & (gy >= 0) & (gy < H); gx, gy = gx[ok], gy[ok]
    better = rb[gy, gx] < r
    img[gy[better], gx[better]] = col; rb[gy[better], gx[better]] = r
im = Image.fromarray(img.astype(np.uint8)); dr = ImageDraw.Draw(im)
T = np.unique(np.sort(tri[fl == 1], 1), axis=0)
ec = defaultdict(int)
for a, b, c in T:
    for e in ((a, b), (b, c), (a, c)): ec[e] += 1
for (a, b), n in ec.items():
    if n != 1 or co[a, 2] < 0.6 or np.linalg.norm(co[a, :2] - C) > 0.16: continue
    (xa, ya), (xb, yb) = [uv(co[v]) for v in (a, b)]
    if abs(xa - xb) < W / 2: dr.line([xa, ya, xb, yb], fill=(255, 240, 0), width=2)
for zz in np.arange(0.6, 0.951, 0.05):
    yy = (z1 - zz) / (z1 - z0) * H; dr.line([0, yy, 12, yy], fill=(255, 255, 255)); dr.text((14, yy - 6), f'{zz:.2f}', fill=(255, 255, 255))
for a in (-180, -90, 0, 90):
    xx = (a + 180) / 360 * W; dr.line([xx, 0, xx, H], fill=(90, 90, 90)); dr.text((xx + 3, 3), {-180: 'front', -90: '-x', 0: 'back', 90: '+x'}[a], fill=(255, 255, 255))
im.save(sys.argv[2]); print('UNWRAP', sys.argv[2])
