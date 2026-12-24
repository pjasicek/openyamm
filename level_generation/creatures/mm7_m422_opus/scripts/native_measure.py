"""Widths of the native standing sprite per height (metres at 1.685 m for 201 px) and a gridded enlargement with height marks."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m422/native'; S = 1.685 / 201; K = 6; W = []
for v in (0, 2, 4):
    im = Image.open(N / f'm422sa{v}.png').convert('RGBA'); a = np.asarray(im); m = a[..., 3] > 0; ys, xs = np.nonzero(m); y1 = ys.max() + 1; cx = (xs.min() + xs.max()) / 2; print('view', v, 'box', xs.min(), ys.min(), xs.max() + 1, y1)
    for z in (1.66, 1.60, 1.55, 1.5, 1.45, 1.42, 1.38, 1.34, 1.30, 1.2, 1.1, 1.0, .95, .9, .8, .7, .6, .5, .42, .36, .3, .2, .1, .04): 
        r = np.flatnonzero(m[int(y1 - z / S)]); print(f'{z:.2f}', *(f'{(x - cx) * S:.2f}' for x in (r[0], r[-1] + 1)) , end=' | ')
    print(); b = im.crop((xs.min() - 6, ys.min() - 2, xs.max() + 7, y1 + 2)); o = Image.new('RGB', b.size, (120, 124, 130)); o.paste(b, (0, 0), b); o = o.resize((b.width * K, b.height * K), Image.LANCZOS); d = ImageDraw.Draw(o)
    for z in np.arange(0, 1.7, .1): y = (y1 - z / S - ys.min() + 2) * K; d.line((0, y, 18, y), fill=(255, 255, 0)); d.text((20, y - 6), f'{z:.1f}', fill=(255, 255, 0))
    W.append(o)
h = max(x.height for x in W); o = Image.new('RGB', (sum(x.width for x in W), h)); x0 = 0
for x in W: o.paste(x, (x0, 0)); x0 += x.width
o.save(P / 'review/inputs/native_measure.png')
