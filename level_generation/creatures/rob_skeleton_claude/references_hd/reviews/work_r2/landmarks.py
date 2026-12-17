"""Face landmark check for head fronts.
Usage: landmarks.py <base front> <new front> <out prefix> name:x0,y0,x1,y1 [...]
For each box (in base coordinates): NCC of gradient magnitude, search +-40 px; also dark-blob centroid inside box
(darkest 12 % of opaque pixels) in both images. Writes <out>_face.png: new image with base gradient edges in red."""
import sys
import numpy as np
from PIL import Image


def lum(p):
    from PIL import ImageFilter
    a = np.array(Image.open(p).convert("RGBA").filter(ImageFilter.GaussianBlur(3))).astype(float)
    L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    return L, a


def grad(L):
    gy, gx = np.gradient(L)
    return np.hypot(gx, gy)


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return (a * b).sum() / d if d else 0


def dark_centroid(L, alpha, box):
    x0, y0, x1, y1 = box
    sub = L[y0:y1, x0:x1]
    al = alpha[y0:y1, x0:x1] > 200
    if al.sum() < 10:
        return None
    t = np.percentile(sub[al], 12)
    m = (sub <= t) & al
    ys, xs = np.nonzero(m)
    return xs.mean() + x0, ys.mean() + y0


def main():
    bL, ba = lum(sys.argv[1])
    nL, na = lum(sys.argv[2])
    out = sys.argv[3]
    bg, ng = grad(bL), grad(nL)
    R = 40
    for spec in sys.argv[4:]:
        name, coords = spec.split(':')
        x0, y0, x1, y1 = [int(v) for v in coords.split(',')]
        tpl = bg[y0:y1, x0:x1]
        best = (-2, 0, 0)
        for dy in range(-R, R + 1):
            for dx in range(-R, R + 1):
                c = ncc(tpl, ng[y0 + dy:y1 + dy, x0 + dx:x1 + dx])
                if c > best[0]:
                    best = (c, dx, dy)
        cb = dark_centroid(bL, ba[..., 3], (x0, y0, x1, y1))
        cn = dark_centroid(nL, na[..., 3], (x0, y0, x1, y1))
        dc = None if cb is None or cn is None else (round(cn[0] - cb[0], 1), round(cn[1] - cb[1], 1))
        print(f'{name}: ncc_grad best dx={best[1]} dy={best[2]} (r={best[0]:.3f}); dark-centroid shift {dc}')
    # overlay: base edges on new
    e = bg > np.percentile(bg[ba[..., 3] > 200], 90)
    img = np.array(Image.open(sys.argv[2]).convert('RGB')).astype(np.uint8)
    img[e] = (255, 0, 0)
    Image.fromarray(img).save(out + '_face.png')


main()
