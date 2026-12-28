"""far_flicker.py: do thin bones come and go without anti-aliasing? One sample per pixel, 12 small shifts of the picture, at the sizes of LOD2 and LOD3 and smaller: mean share of pixels that change between two shifts, over the bone area; per level and per body region (ribs, limbs)."""
import numpy as np
from far_view import *
at, N, JX, SWJ = poser(('Standing', 'Running')); rng = np.random.default_rng(3); SH = rng.random((12, 2)) - .5
for px, lv in ((220, (0, 1, 2)), (110, (0, 2, 3)), (88, (0, 2, 3)), (50, (0, 3))):
    for l in lv:
        m = level(l, True); r = []
        for k, f, az in (('Standing', 0, 0), ('Standing', 0, 60), ('Running', 5, 90)):
            R, p = at(k, f); ps = [pose(x, R, p, JX, SWJ) for x in m]; n = int(round(px * 2.1 / 1.9)); d, r_, u = axes(az, 5); c = np.array([p[0][0], p[0][1], max(p[0][2] - .05, .35)]); H = np.array([picture(m, ps, az, 5, c + (s[0] * r_ + s[1] * u) * 2.1 / n, 2.1, n, 1)[1] for s in SH]); r.append((np.abs(np.diff(H, axis=0)).sum((1, 2)).mean() / H.sum((1, 2)).mean(), H.sum((1, 2)).std() / H.sum((1, 2)).mean()))
        r = np.array(r).mean(0); print(f'{px} px LOD{l}: changing pixels {r[0]:.2f} of the bone area, area itself varies {100 * r[1]:.1f} %', flush=True)
