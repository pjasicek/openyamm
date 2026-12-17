import sys
import numpy as np
from PIL import Image, ImageDraw
# usage: eyes.py out.png base.png tier.png [tier2.png]
# Centroids: base pupils (darkest 3% in each eye window), tier eyeballs (brightest pixels > thr).
# Also writes a zoom crop of the eye-nose-mouth box with a 10 px grid, base | tiers.
out = sys.argv[1]
paths = sys.argv[2:]
EYES = {'eyeR': (440, 470, 620, 610), 'eyeL': (670, 470, 850, 610)}


def lum(p):
    a = np.array(Image.open(p).convert('RGBA')).astype(np.float32)
    return a[..., :3].mean(axis=2), a


for i, p in enumerate(paths):
    l, a = lum(p)
    print(p.split('creatures/')[-1])
    for n, (x0, y0, x1, y1) in EYES.items():
        w = l[y0:y1, x0:x1]
        if i == 0:
            thr = np.percentile(w, 3)
            m = w <= thr
        else:
            thr = max(170.0, np.percentile(w, 97))
            m = w >= thr
        ys, xs = np.nonzero(m)
        print(f'  {n}: centroid x {xs.mean() + x0:.1f} y {ys.mean() + y0:.1f} (thr {thr:.0f}, n {m.sum()}) '
              f'bbox x {xs.min() + x0}-{xs.max() + x0} y {ys.min() + y0}-{ys.max() + y0}')

x0, y0, x1, y1 = 430, 440, 870, 840
ims = []
for p in paths:
    im = Image.open(p).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    im = bg.convert('RGB').resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for yy in range(0, y1 - y0, 20):
        c = (0, 255, 255) if (yy + y0) % 100 == 0 else (0, 120, 120)
        d.line([(0, yy * 2), (im.width, yy * 2)], fill=c, width=1)
    for xx in range(0, x1 - x0, 20):
        c = (0, 255, 255) if (xx + x0) % 100 == 0 else (0, 120, 120)
        d.line([(xx * 2, 0), (xx * 2, im.height)], fill=c, width=1)
    ims.append(im)
W = sum(i.width for i in ims) + 8 * (len(ims) - 1)
sheet = Image.new('RGB', (W, ims[0].height), (40, 40, 40))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 8
sheet.save(out)
