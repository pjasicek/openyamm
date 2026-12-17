"""Local shift between base head front and tier head fronts per feature window.

usage: landmarks.py base.png name=x0,y0,x1,y1 ... -- tier1.png tier2.png ...
For each window, finds the shift (dx, dy) of the tier's features relative to the base (tier = base moved by dx, dy)
that maximises normalised cross-correlation of gradient magnitude and of dark-mask, within +-30 px.
"""
import sys
import numpy as np
from PIL import Image

args = sys.argv[1:]
sep = args.index('--')
base = args[0]
wins = []
for a in args[1:sep]:
    n, b = a.split('=')
    wins.append((n, tuple(int(v) for v in b.split(','))))
tiers = args[sep + 1:]


def lum(p):
    a = np.array(Image.open(p).convert('RGBA')).astype(np.float32)
    l = a[..., :3].mean(axis=2) * (a[..., 3] / 255.0) + 128 * (1 - a[..., 3] / 255.0)
    return l


def grad(l):
    gy, gx = np.gradient(l)
    return np.hypot(gx, gy)


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


R = 30
bl = lum(base)
bg = grad(bl)
for t in tiers:
    tl = lum(t)
    tg = grad(tl)
    print(t.split('creatures/')[-1])
    for n, (x0, y0, x1, y1) in wins:
        for label, B, T in (('grad', bg, tg), ('dark', (bl < 70).astype(np.float32), (tl < 70).astype(np.float32))):
            ref = B[y0:y1, x0:x1]
            best = (-2, 0, 0)
            for dy in range(-R, R + 1):
                for dx in range(-R, R + 1):
                    c = ncc(ref, T[y0 + dy:y1 + dy, x0 + dx:x1 + dx])
                    if c > best[0]:
                        best = (c, dx, dy)
            print(f'  {n:10s} {label}: dx {best[1]:+d} dy {best[2]:+d} ncc {best[0]:.3f} '
                  f'dist {np.hypot(best[1], best[2]):.1f}')
