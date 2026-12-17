import sys
import os
import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']
HVIEWS = VIEWS[1:]

SETS = [
    ('harpy', 'rob_harpy_claude', 'mm7_m262_claude', ['', 'tier_b', 'tier_c'], 'mm7_m262_claude'),
    ('djinn', 'rob_djinn_claude', 'mm6_djn_claude', ['', 'tier_b', 'tier_c'], 'mm6_djn_claude'),
    ('storm', 'rob_storm_elemental_claude', 'mm6_djn_claude', ['', 'tier_c'], None),
]


def load(p):
    im = Image.open(p)
    return im.mode, im.size, np.asarray(im.convert('RGBA')).astype(np.int32)


def stats(p, bp):
    mode, size, a = load(p)
    _, bsize, b = load(bp)
    al = a[..., 3]
    bl = b[..., 3]
    out = '%s %dx%d' % (mode, size[0], size[1])
    if size != bsize:
        return out + ' SIZE MISMATCH base %dx%d' % bsize
    m = al >= 128
    bm = bl >= 128
    iou = (m & bm).sum() / max(1, (m | bm).sum())
    exact = (al == bl).mean()
    semi = ((al > 0) & (al < 255)).sum()
    rgb0 = (a[..., :3][al == 0].sum(axis=1) > 0).sum()
    # bright halo: pixels with alpha in (0,255) and luminance > 220
    lum = a[..., :3].mean(axis=2)
    halo = ((al > 0) & (al < 200) & (lum > 220)).sum()
    # border touch
    border = int(m[0, :].sum() + m[-1, :].sum() + m[:, 0].sum() + m[:, -1].sum())
    return out + ' iou=%.4f alpha_equal=%.4f semi=%d rgb_under_a0=%d bright_semi=%d border=%d' % (
        iou, exact, semi, rgb0, halo, border)


for name, proj, base, tiers, hbase in SETS:
    for t in tiers:
        for v in VIEWS:
            p = os.path.join(C, proj, 'references_hd', t, v)
            bp = os.path.join(C, base, 'references_hd', v)
            print(name, t or 'A', v, stats(p, bp))
    if hbase:
        for t in ['', 'tier_b', 'tier_c']:
            for v in HVIEWS:
                p = os.path.join(C, proj, 'references_hd', 'head', t, v)
                bp = os.path.join(C, 'rise_of_baa', 'work_l1', 'head_bases', hbase, v)
                print(name, 'head', t or 'A', v, stats(p, bp))
