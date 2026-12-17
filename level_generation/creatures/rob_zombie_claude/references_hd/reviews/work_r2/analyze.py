"""Reviewer 2 analysis: alpha stats, IoU vs base, comparison sheets. Usage: analyze.py <config name>"""
import sys
import json
import numpy as np
from PIL import Image, ImageDraw

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']
HVIEWS = ['01_front.png', '02_back.png', '03_left.png', '04_right.png']

CONFIGS = {
    'skel': dict(
        out=C + 'rob_skeleton_claude/references_hd/reviews/work_r2/',
        base=C + 'mm7_m398_claude/references_hd/',
        hbase=C + 'rise_of_baa/work_l1/head_bases/mm7_m398_claude/',
        tiers={'A': (C + 'rob_skeleton_claude/references_hd/', 'xm1199', C + 'rob_skeleton_claude/references_hd/head/'),
               'B': (C + 'rob_skeleton_claude/references_hd/tier_b/', 'xm1200',
                     C + 'rob_skeleton_claude/references_hd/head/tier_b/'),
               'C': (C + 'rob_skeleton_claude/references_hd/tier_c/', 'xm1201',
                     C + 'rob_skeleton_claude/references_hd/head/tier_c/')}),
    'zomb': dict(
        out=C + 'rob_zombie_claude/references_hd/reviews/work_r2/',
        base=C + 'mm7_m438_claude/references_hd/',
        hbase=C + 'rise_of_baa/work_l1/head_bases/mm7_m438_claude/',
        tiers={'A': (C + 'rob_zombie_claude/references_hd/tier_a/', 'xm1229',
                     C + 'rob_zombie_claude/references_hd/head/tier_a/'),
               'B': (C + 'rob_zombie_claude/references_hd/tier_b/', 'xm1230',
                     C + 'rob_zombie_claude/references_hd/head/tier_b/')}),
}


def load(p):
    return np.array(Image.open(p).convert('RGBA'))


def stats(a, b=None):
    al = a[..., 3]
    m = al > 127
    r = dict(size=[a.shape[1], a.shape[0]], semi=round(float(((al > 0) & (al < 255)).mean() * 100), 3),
             rgb_under_zero=int((a[al == 0][:, :3].max(axis=1) > 0).sum()))
    ys, xs = np.nonzero(m)
    r['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    border = np.concatenate([al[0], al[-1], al[:, 0], al[:, -1]])
    r['border_opaque'] = int((border > 0).sum())
    # bright near-white edge pixels (halo)
    edge = m & ~np.pad(m, 1)[2:, 1:-1] | m & ~np.pad(m, 1)[:-2, 1:-1]
    rgb = a[..., :3].astype(int)
    r['edge_white_pct'] = round(float(((rgb.min(axis=2) > 225) & edge).sum() / max(edge.sum(), 1) * 100), 2)
    if b is not None:
        mb = b[..., 3] > 127
        r['iou'] = round(float((m & mb).sum() / (m | mb).sum()), 4)
    return r


def flat(a, bg=(128, 128, 128)):
    im = Image.fromarray(a)
    out = Image.new('RGBA', im.size, bg + (255,))
    out.alpha_composite(im)
    return out.convert('RGB')


def overlay(a, b):
    """New image greyed, base outline in red, new outline in cyan."""
    ma = a[..., 3] > 127
    mb = b[..., 3] > 127
    img = np.array(flat(a)).astype(float) * 0.6 + 40
    img = img.clip(0, 255).astype(np.uint8)

    def edge(m):
        e = np.zeros_like(m)
        e[1:-1, 1:-1] = m[1:-1, 1:-1] & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
        return e
    eb, ea = edge(mb), edge(ma)
    for _ in range(1):
        eb = eb | np.roll(eb, 1, 0) | np.roll(eb, 1, 1)
        ea = ea | np.roll(ea, 1, 0) | np.roll(ea, 1, 1)
    img[ea] = (0, 255, 255)
    img[eb] = (255, 0, 0)
    return Image.fromarray(img)


def main():
    cfg = CONFIGS[sys.argv[1]]
    rep = {}
    for t, (d, xm, hd) in cfg['tiers'].items():
        rows = []
        for v in VIEWS:
            a = load(d + v)
            b = load(cfg['base'] + v)
            rep[f'{t} {v}'] = stats(a, b)
            rows.append((flat(b), flat(a), overlay(a, b)))
        # sheet: per view three columns base|new|overlay, at 1/2 scale
        w, h = 512, 768
        sheet = Image.new('RGB', (w * 3, h * 5), (60, 60, 60))
        for i, (bb, aa, oo) in enumerate(rows):
            for j, im in enumerate((bb, aa, oo)):
                sheet.paste(im.resize((w, h), Image.LANCZOS), (j * w, i * h))
        sheet.save(cfg['out'] + f'body_{t}_sheet.png')
        # full-size side-by-side for each view
        for v, (bb, aa, oo) in zip(VIEWS, rows):
            s = Image.new('RGB', (1024 * 2, 1536), (0, 0, 0))
            s.paste(bb, (0, 0))
            s.paste(aa, (1024, 0))
            s.save(cfg['out'] + f'body_{t}_{v[:2]}_pair.png')
            oo.save(cfg['out'] + f'body_{t}_{v[:2]}_ovl.png')
        # head
        hrows = []
        for v in HVIEWS:
            a = load(hd + v)
            b = load(cfg['hbase'] + v)
            rep[f'{t} head {v}'] = stats(a, b)
            hrows.append((flat(b), flat(a), overlay(a, b)))
        hs = 418
        sheet = Image.new('RGB', (hs * 3, hs * 4), (60, 60, 60))
        for i, (bb, aa, oo) in enumerate(hrows):
            for j, im in enumerate((bb, aa, oo)):
                sheet.paste(im.resize((hs, hs), Image.LANCZOS), (j * hs, i * hs))
        sheet.save(cfg['out'] + f'head_{t}_sheet.png')
        # maestro scaled x2
        for f in ('standing_views.png', 'attack_front.png'):
            n = Image.open(C + f'rise_of_baa/native/{xm}/{f}').convert('RGBA')
            flat(np.array(n)).save(cfg['out'] + f'maestro_{t}_{f}')
    with open(cfg['out'] + 'stats.json', 'w') as fh:
        json.dump(rep, fh, indent=1)
    for k, v in rep.items():
        print(k, v)


main()
