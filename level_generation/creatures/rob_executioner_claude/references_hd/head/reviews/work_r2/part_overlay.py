"""Reviewer 2: draw the input render's part boundaries (skin, horn) over each master, enlarged crops,
and measure how far the master's part boundaries sit from the input's (horn and skin/hair)."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews' / 'work_r2'


def rgba(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)


def smooth(mask, r=2):
    st = np.ones((3, 3), bool)
    m = ndimage.binary_closing(mask, st, iterations=r)
    m = ndimage.binary_opening(m, st, iterations=r)
    m = ndimage.binary_fill_holes(m)
    lab, n = ndimage.label(m)
    if n == 0:
        return m
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    keep = sizes > 400
    return keep[lab]


def segs(im):
    r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
    inside = a > 127
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1)
    # horn includes the dark tip: brownish/ivory with G fairly close to R
    horn = inside & (g > 0.55 * r) & (r > 45) & (sat < 0.75) & ~((r > 200) & (b < 60) & (g < 0.8 * r))
    skin = inside & (r > 55) & (g < 0.5 * r) & (b < 0.6 * r)
    flame = inside & (r > 200) & (g > 60) & (b < 0.55 * g) & (g < 0.92 * r)
    return smooth(horn & ~flame, 2), smooth(skin | flame, 2)


def edge(mask):
    return mask & ~ndimage.binary_erosion(mask, np.ones((3, 3), bool))


def offsets(a, b, region=None):
    ea, eb = edge(a), edge(b)
    if region is not None:
        ea &= region
        eb &= region
    dta = ndimage.distance_transform_edt(~eb)
    d = dta[ea]
    return d


views = {
    '01_front': (300, 440, 730, 800),
    '00_three_quarter': (380, 470, 780, 800),
    '03_left': (270, 360, 620, 800),
    '04_right': (400, 360, 760, 800),
    '02_back': (290, 540, 730, 760),
}
report = []
for v, box in views.items():
    m = rgba(HEAD / f'{v}.png')
    r = rgba(HEAD / 'input_renders' / f'{v}.png')
    hm, sm = segs(m)
    hr, sr = segs(r)
    inner = ndimage.binary_erosion(r[..., 3] > 127, np.ones((3, 3), bool), iterations=4)
    for name, a, b in (('horn', hm, hr), ('skin', sm, sr)):
        d = offsets(a, b, inner)
        d2 = offsets(b, a, inner)
        if d.size and d2.size:
            report.append(f'{v} {name}: internal edge offset master->input p50 {np.median(d):.1f} p95 '
                          f'{np.percentile(d, 95):.1f} max {d.max():.1f}; input->master p95 '
                          f'{np.percentile(d2, 95):.1f} max {d2.max():.1f}; area master {int(a.sum())} input {int(b.sum())}')
    base = m.copy()
    bg = np.full(base.shape[:2] + (3,), 128)
    al = base[..., 3:4] / 255.0
    comp = (base[..., :3] * al + bg * (1 - al)).astype(np.uint8)
    comp[edge(hr)] = (0, 255, 0)
    comp[edge(sr)] = (0, 220, 255)
    x0, y0, x1, y1 = box
    crop = Image.fromarray(comp[y0:y1, x0:x1])
    crop.resize((crop.width * 2, crop.height * 2), Image.NEAREST).save(OUT / f'parts_{v}.png')

text = '\n'.join(report)
print(text)
(OUT / 'part_overlay.txt').write_text(text + '\n')
