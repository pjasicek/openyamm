"""shadow_mask.py <cand tag> <out.png>: the shadow alone, free of the ground's colour: 1 - (picture with shadows) / (picture without). Installed against candidate, every shadow level and sun. Ground: overlap (IoU) of the shadows darker than a third of the deepest; body: share of pixels whose shading changes by more than 15 % (spots or leaks). Sheet: picture enlarged, installed | candidate | difference of the masks."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import uniform_filter
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; t, out = sys.argv[1:3]; PX = {0: 1200, 1: 550, 2: 400, 3: 200}; rows = []
rd = lambda f: np.asarray(Image.open(f).convert('RGB')).astype(float)
for l, px in PX.items():
    for h in ('08', '15'):
        for v in ('sf', 'sb', 'wk', 'at', 'dh', 'dd'):
            off, a, b = (rd(D / k / f'{v}_{px}_L0.png') for k in (f'shoff_{h}', f'sh{l}_old_{h}', f'sh{l}_{t}_{h}')); m = rd(D / f'sh{l}_old_{h}' / f'{v}_{px}_L0_m.png'); z = m.reshape(-1, 3); z = z[z.max(1) > 0]; fig = (abs(m - np.median(np.r_[z[:3000], z[-3000:]], 0)).max(2) > 12) & (m.max(2) > 0)
            s = lambda x: np.clip(1 - uniform_filter(x.sum(2), 3) / np.maximum(uniform_filter(off.sum(2), 3), 6), 0, 1); A, B = s(a), s(b); g = ~fig & (off.sum(2) > 24); top = np.percentile(A[g], 99.8); lim = max(top / 3, .05); ga, gb = (A > lim) & g, (B > lim) & g; d = B - A
            print(f'S{l} {h} {v}: ground shadow depth {top:.2f}, pixels {ga.sum():6d}, IoU {100 * (ga & gb).sum() / max((ga | gb).sum(), 1):5.1f} % | body: darker by > .15 on {100 * (d[fig] > .15).mean():.3f} %, lighter on {100 * (d[fig] < -.15).mean():.3f} %')
            if h == '15':
                u = np.argwhere(ga | fig); (y0, x0), (y1, x1) = u.min(0), u.max(0) + 1; k = 420 / (y1 - y0); q = [np.clip(x[y0:y1, x0:x1] * 2.2, 0, 255) for x in (a, b)] + [np.repeat(np.clip(128 + d[y0:y1, x0:x1, None] * 400, 0, 255), 3, 2)]; r = Image.new('RGB', (1500, 436), (30, 30, 34)); x = 0
                for p, n in zip(q, ('installed', 'candidate', 'mask difference')): im = Image.fromarray(p.astype('u1')); w = min(int(im.width * k), 495); im = im.resize((w, int(im.height * w / im.width)), 1); r.paste(im, (x, 14)); ImageDraw.Draw(r).text((x + 2, 1), f'S{l} {v} {n}', fill='white'); x += 500
                rows.append(r)
o = Image.new('RGB', (3000, 436 * ((len(rows) + 1) // 2))); [o.paste(r, (i % 2 * 1500, i // 2 * 436)) for i, r in enumerate(rows)]; o.save(out); print(out, o.size)
