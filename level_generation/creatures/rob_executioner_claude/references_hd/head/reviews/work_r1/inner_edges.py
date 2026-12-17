"""Inner-edge shifts (reviewer 1): render horn/ear edges that border hair, distance to the master's matching edge.

For each view: take the render's horn mask and skin mask; keep only their boundary pixels that lie inside the figure
(not on the alpha outline) and border hair; measure the distance from each to the master's horn/skin boundary.
Also: the thickness of each band where the master paints a different material (hair->horn, hair->skin).
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
VIEWS = ('01_front', '00_three_quarter', '03_left', '02_back', '04_right')


def classes(path: Path) -> dict:
    m = np.asarray(Image.open(path).convert('RGBA')).astype(int)
    r, g, b, a = m[..., 0], m[..., 1], m[..., 2], m[..., 3]
    lum = (r + g + b) / 3
    op = a == 255
    hot = op & (r > 200) & (r - b > 120) & (g > 60)
    horn = op & (lum > 70) & (r - g < 40) & ~hot
    red = op & (r > g + 40) & (r > b + 30) & ~hot
    hair = op & (lum < 50) & ~red
    out = {'opaque': op, 'hot': hot}
    for k, v in (('horn', horn), ('red', red), ('hair', hair)):
        v = ndimage.binary_closing(ndimage.binary_opening(v, iterations=1), iterations=3)
        lab, n = ndimage.label(v)
        if n:
            s = ndimage.sum(v, lab, range(1, n + 1))
            v = np.isin(lab, [i + 1 for i, x in enumerate(s) if x > 300])
        out[k] = ndimage.binary_fill_holes(v) if k != 'hair' else v
    return out


for view in VIEWS:
    cr = classes(HEAD / 'input_renders' / f'{view}.png')
    cm = classes(HEAD / f'{view}.png')
    interior = ndimage.binary_erosion(cr['opaque'], iterations=4)
    near_hair_r = ndimage.binary_dilation(cr['hair'], iterations=3)
    line = [view]
    for key in ('horn', 'red'):
        er = cr[key] & ~ndimage.binary_erosion(cr[key])
        em = cm[key] & ~ndimage.binary_erosion(cm[key])
        sel = er & interior & near_hair_r
        if not sel.any() or not em.any():
            line.append(f'{key}: n/a')
            continue
        d = ndimage.distance_transform_edt(~em)[sel]
        line.append(f'{key}/hair edge px {int(sel.sum())}: offset p50 {np.median(d):.1f} p90 {np.percentile(d, 90):.1f} '
                    f'p98 {np.percentile(d, 98):.1f}')
    print(' | '.join(line))
    for name, band in (('hair->horn', cr['hair'] & cm['horn']), ('hair->skin', cr['hair'] & cm['red'])):
        band = ndimage.binary_opening(band, iterations=1)
        lab, n = ndimage.label(band)
        if not n:
            continue
        s = ndimage.sum(band, lab, range(1, n + 1))
        edt = ndimage.distance_transform_edt(band)
        rows = []
        for i in np.argsort(s)[::-1][:4]:
            if s[i] < 150:
                break
            ys, xs = np.where(lab == i + 1)
            thick = 2 * edt[lab == i + 1].max()
            rows.append(f'{int(s[i])}px x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} thick~{thick:.0f}')
        if rows:
            print(f'   {name} bands: ' + '; '.join(rows))
