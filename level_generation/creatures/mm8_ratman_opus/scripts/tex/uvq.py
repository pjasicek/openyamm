"""Numbers of the frozen UVs per part (density px/m, stretch) and a picture of the atlas by part: uvq.py -> work/tmp/uv_<set>.png"""
import sys, colorsys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; WD = P / 'work'
for w, S in (('Head', 1024), ('Body', 2048), ('Sword', 1024)):
    f = WD / f'frozen/geo_{w}.npz'
    if not f.exists(): continue
    q = np.load(f); T = q['v'][q['f']]; uv = q['uv'] * S; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; l1 = np.maximum(np.linalg.norm(e1, axis=1), 1e-9); x2 = (e1 * e2).sum(1) / l1; y2 = np.sqrt(np.maximum((e2 ** 2).sum(1) - x2 ** 2, 1e-18)); a = l1 * y2 / 2; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; Ju = d1 / l1[:, None]; Jv = (d2 - Ju * x2[:, None]) / y2[:, None]; sv = np.linalg.svd(np.stack([Ju, Jv], 2), compute_uv=False); den = np.sqrt(sv[:, 0] * sv[:, 1]); st = sv[:, 0] / np.maximum(sv[:, 1], 1e-9); p = q['part'].astype(str)
    def wq(v, k, x): o = np.argsort(v[k]); c = np.cumsum(a[k][o]); return v[k][o][np.searchsorted(c, x * c[-1]).clip(0, len(o) - 1)]
    vis = ~q['lin'] & ~q['hid']; print(w, 'visible median px/m', wq(den, vis, .5).round(), 'stretch p90', wq(st, vis, .9).round(2))
    im = Image.new('RGB', (S, S)); d = ImageDraw.Draw(im); u = np.unique(p)
    for n in u:
        for nm, k in ((n, (p == n) & vis), (n + ' hid', (p == n) & q['hid']), (n + ' lin', (p == n) & q['lin'])):
            if k.any(): print(f'   {nm:14s} area {a[k].sum():.3f} px/m p10 {wq(den, k, .1):.0f} median {wq(den, k, .5):.0f} p90 {wq(den, k, .9):.0f} stretch p90 {wq(st, k, .9):.2f}')
        c = tuple(int(255 * x) for x in colorsys.hsv_to_rgb(list(u).index(n) / len(u), .7, .9))
        for i in np.flatnonzero(p == n): c_ = c if vis[i] else tuple(x // 3 for x in c); d.polygon([(x, S - y) for x, y in uv[i]], fill=c_)
    im.save(WD / f'tmp/uv_{w}.png'); m = np.asarray(im).max(2) > 0; print('   atlas use', round(float(m.mean()), 3))
