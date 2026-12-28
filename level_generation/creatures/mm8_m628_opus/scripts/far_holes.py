"""far_holes.py: brightness of the holes at every switch: each far level at its largest size against LOD0, only the pixels where LOD0 shows a lining, the mouth or a socket (parts from work/dark/flat of dark_view.py)."""
import numpy as np
import dark_view as D
from far_view import *
VIEWS = [('Standing', 0, 0, 0), ('Standing', 0, 40, 0), ('Standing', 0, 90, 0), ('Standing', 0, 270, 0), ('Attack', 25, 0, 0), ('Attack', 25, 40, 0), ('Run', 5, 0, 0), ('Dead', 0, 40, 25)]
at, N, JX, SWJ = poser({v[0] for v in VIEWS}); L0 = level(0); LB = [m[:4] + [P / 'work/dark/flat' / (s + '_basecolor.png')] + m[5:] for m, s in zip(L0, ('m628', 'm628_head', 'm628_bow'))]; K = list(D.CLS); ref = np.array([np.array(D.CLS[k]) / max(D.CLS[k]) for k in K])
for l, PX in ((1, 550), (2, 220), (3, 88)):
    acc = {}; F = level(l)
    for k, fr, az, el in VIEWS:
        px = int(round(2.5 * PX / 2 * (1.5 if k == 'Dead' else 1))); R, p = at(k, fr); c = np.array([p[0][0], p[0][1], max(p[0][2] - .05, .35)]); im = [picture(m, [pose(x, R, p, JX, SWJ) for x in m], az, el, c, 2.5, px, 4) for m in (L0, F, LB)]
        a, b = [enc(np.clip(i[0], 0, 1)).max(2) * 255 for i in im[:2]]; q = enc(np.clip(im[2][0], 0, 1)); q = q / np.maximum(q.max(2, keepdims=True), 1e-6); d = ((q[:, :, None] - ref) ** 2).sum(-1); lab = np.where((d.min(-1) < .03) & (im[2][1] > .99) & (im[1][1] > .99), d.argmin(-1), -1)
        for i, n in enumerate(K):
            m = lab == i; m &= (a < 75) if n == 'skull' else True
            if n not in ('other', 'ribs') and m.any(): acc.setdefault('sockets' if n == 'skull' else n, []).append(np.c_[a[m], b[m]])
    print(f'level {l}:', '; '.join(f"{n} {np.concatenate(x)[:, 0].mean():.0f} -> {np.concatenate(x)[:, 1].mean():.0f} ({np.concatenate(x)[:, 1].mean() / np.concatenate(x)[:, 0].mean():.2f}, {sum(map(len, x))} px)" for n, x in acc.items()))
