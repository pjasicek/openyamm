import sys
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
FAM = {
    'harpy': ('rob_harpy_claude', 'mm7_m262_claude', ['', 'tier_b/', 'tier_c/'], True),
    'djinn': ('rob_djinn_claude', 'mm6_djn_claude', ['', 'tier_b/', 'tier_c/'], True),
    'storm': ('rob_storm_elemental_claude', 'mm6_djn_claude', ['', 'tier_c/'], False),
}
BODY = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
HEAD = ['01_front', '02_back', '03_left', '04_right']


def load(p):
    return np.array(Image.open(p).convert('RGBA'))


def edge(mask):
    m = Image.fromarray((mask * 255).astype(np.uint8))
    er = np.array(m.filter(ImageFilter.MinFilter(5))) > 127
    return mask & ~er


def metrics(tp, bp):
    t = load(tp)
    b = load(bp)
    out = {'size': Image.open(tp).size, 'mode': Image.open(tp).mode}
    if t.shape != b.shape:
        out['shape_mismatch'] = (t.shape, b.shape)
        return out, t, b
    ta = t[..., 3] > 127
    ba = b[..., 3] > 127
    out['iou'] = round((ta & ba).sum() / max(1, (ta | ba).sum()), 4)
    out['only_tier'] = int((ta & ~ba).sum())
    out['only_base'] = int((ba & ~ta).sum())
    a = t[..., 3]
    out['partial_frac'] = round(((a > 0) & (a < 255)).sum() / max(1, (a > 0).sum()), 4)
    out['rgb_under_a0'] = int((t[..., :3][a == 0].max()) if (a == 0).any() else 0)
    e = edge(ta)
    lum = t[..., :3].astype(float).mean(axis=2)
    out['edge_lum'] = round(float(lum[e].mean()), 1)
    inner = ta & ~e
    out['inner_lum'] = round(float(lum[inner].mean()), 1)
    out['edge_white_frac'] = round(float((lum[e] > 200).mean()), 4)
    ys, xs = np.nonzero(ta)
    out['bbox'] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    ys, xs = np.nonzero(ba)
    out['base_bbox'] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    # touching the canvas border
    out['touch_border'] = bool(ta[0].any() or ta[-1].any() or ta[:, 0].any() or ta[:, -1].any())
    return out, t, b


def panel(t, b, path, scale):
    h, w = t.shape[:2]
    bg = np.full((h, w, 3), 128, np.uint8)

    def comp(x):
        al = x[..., 3:4].astype(float) / 255
        return (x[..., :3] * al + bg * (1 - al)).astype(np.uint8)
    tc = comp(t)
    bc = comp(b)
    ov = tc.copy()
    if t.shape == b.shape:
        be = edge(b[..., 3] > 127)
        te = edge(t[..., 3] > 127)
        ov[be] = [255, 0, 0]
        ov[te & ~be] = [0, 255, 0]
    img = np.concatenate([bc, tc, ov], axis=1)
    im = Image.fromarray(img)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    im.save(path)


def main():
    fam = sys.argv[1]
    proj, base, tiers, heads = FAM[fam]
    work = C + proj + '/references_hd/reviews/work_r1/'
    for tier in tiers:
        tag = tier.strip('/') or 'tier_a'
        for v in BODY:
            tp = C + proj + '/references_hd/' + tier + v + '.png'
            bp = C + base + '/references_hd/' + v + '.png'
            m, t, b = metrics(tp, bp)
            print(tag, v, m)
            panel(t, b, work + 'cmp_%s_%s.png' % (tag, v), 0.5)
        if heads:
            hdir = C + proj + '/references_hd/head/' + tier
            for v in HEAD:
                tp = hdir + v + '.png'
                bp = C + 'rise_of_baa/work_l1/head_bases/' + base + '/' + v + '.png'
                m, t, b = metrics(tp, bp)
                print('head', tag, v, m)
                panel(t, b, work + 'head_%s_%s.png' % (tag, v), 0.4)


main()
