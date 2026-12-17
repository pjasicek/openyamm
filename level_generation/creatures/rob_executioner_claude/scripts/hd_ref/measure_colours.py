"""Colour classes of an image (opaque pixels): gold (hue 35-65, s > .45), molten (hue < 35 or > 340, s > .5, v > .45),
dark rest (everything else); per class the share and the median RGB and linear luminance, and the rest split by
height thirds (upper body vs legs) when --rows. Args: <png> [<png> ...] [--rows]"""
import sys
import numpy as np
from PIL import Image
rows = '--rows' in sys.argv
for path in [a for a in sys.argv[1:] if not a.startswith('--')]:
    im = Image.open(path).convert('RGBA'); a = np.asarray(im).astype(float)
    op = a[..., 3] > 200
    if (~op).sum() == 0:      # no alpha: background = the corner colour
        op = np.abs(a[..., :3] - a[0, 0, :3]).sum(-1) > 30
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(float)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    gold = op & (h > 35) & (h < 65) & (s > 0.45)
    molt = op & ((h < 35) | (h > 340)) & (s > 0.5) & (v > 0.45)
    rest = op & ~gold & ~molt
    lum = lambda m: float(np.median((((a[..., :3][m]) / 255) ** 2.2) @ [0.2126, 0.7152, 0.0722])) if m.any() else None
    out = {}
    for n, m in (('gold', gold), ('molten', molt), ('rest', rest)):
        out[n] = dict(share=round(float(m.sum() / op.sum()), 3), rgb=np.median(a[..., :3][m], 0).round().tolist() if m.any() else None, lum=lum(m))
    if rows:
        ys = np.nonzero(op.any(1))[0]; y0, y1 = ys.min(), ys.max(); yy = np.arange(a.shape[0])[:, None]
        for n, lo, hi in (('rest_upper', 0.15, 0.45), ('rest_legs', 0.6, 0.95)):
            m = rest & (yy >= y0 + lo * (y1 - y0)) & (yy < y0 + hi * (y1 - y0))
            out[n] = dict(rgb=np.median(a[..., :3][m], 0).round().tolist(), lum=lum(m))
    print('COLOURS', path.split('/')[-1], {k: v for k, v in out.items()})
