"""Boot tops in master views: per leg (alpha runs at y=1250), the boot top at the leg centre (first row from y 950 down where 60 %
of the centre band is leather: red over blue and green, not the orange stripe) and the cuff crease (darkest row 30-110 px
below the top, centre band mean value). Usage: boot_probe.py <png> [png ...]"""
import colorsys
import sys

import numpy as np
from PIL import Image


def leather(px):
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    stripe = b < 0.6 * g            # orange: blue far under green; leather keeps blue near green
    return (r - b > 15) & (r > g) & ~stripe


def legs(a, y):
    row = a[y] > 128
    runs, x = [], 0
    while x < len(row):
        if row[x]:
            x0 = x
            while x < len(row) and row[x]:
                x += 1
            if x - x0 > 40:
                runs.append((x0, x - 1))
        x += 1
    return runs


def probe(path):
    im = np.asarray(Image.open(path).convert('RGBA')).astype(int)
    rgb, a = im[..., :3], im[..., 3]
    L = leather(rgb)
    out = []
    for x0, x1 in legs(a, 1250):
        cx = (x0 + x1) // 2
        band = slice(cx - 6, cx + 7)
        y = 950
        while y < 1400 and L[y, band].mean() <= 0.6:
            y += 1
        top = y
        val = rgb[top:top + 140, band].max(2).mean(1)
        k = 30 + int(np.argmin(val[30:110])) if len(val) >= 110 else None
        out.append(dict(x=(x0, x1), cx=cx, top=top, crease=top + k if k else None))
    return out


for p in sys.argv[1:]:
    print(p.split('references_hd/')[-1], [(o['x'], o['top'], o['crease']) for o in probe(p)])
